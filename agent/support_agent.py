import csv
import json
import argparse
from tools import (
    classify_department,
    assess_priority,
    extract_entities,
    analyze_sentiment,
    search_faq,
    generate_response,
    log_decision,
)


def process_ticket(row: dict) -> dict:
    ticket_id = row.get('Ticket ID') or row.get('ticket_id') or 'UNKNOWN'
    text_fields = ' '.join(filter(None, [row.get('Ticket Subject', ''), row.get('Ticket Description', '')]))
    sent = analyze_sentiment(text_fields)
    dept = classify_department(text_fields)

    entities = extract_entities(text_fields)

    # base priority from heuristics
    priority_res = assess_priority(text_fields, sentiment=sent['sentiment'])

    # allow CSV-specified priority to override (if present)
    csv_priority = (row.get('Ticket Priority') or row.get('ticket_priority') or '').strip()
    priority_source = 'heuristic'
    if csv_priority:
        up = csv_priority.capitalize()
        if up in ('Low', 'Medium', 'High', 'Critical'):
            priority_res['priority'] = up
            priority_res['reason'] = f"overrode from CSV value: {up}"
            priority_source = 'csv'

    faqs = search_faq(text_fields)

    # VIP / escalation logic (extended rules)
    vip_customer = False
    vip_domains = ['@vip.com', '@enterprise.com']
    prod = (row.get('Product Purchased') or row.get('product_purchased') or '').lower()
    email = (row.get('Customer Email') or row.get('customer_email') or '').lower()

    if 'enterprise' in prod or any(email.endswith(d) for d in vip_domains):
        vip_customer = True

    # use CSAT from CSV to increase urgency for unhappy customers
    csat_raw = row.get('Customer Satisfaction Rating') or row.get('customer_satisfaction_rating') or ''
    csat = None
    try:
        csat = int(str(csat_raw).strip())
    except Exception:
        csat = None

    escalation = False
    if priority_res['priority'] in ('High', 'Critical') and sent['sentiment'] == 'Frustrated':
        escalation = True
    if vip_customer and priority_res['priority'] in ('Medium', 'High', 'Critical'):
        escalation = True
    if 'urgent' in (text_fields or '').lower() or 'asap' in (text_fields or '').lower():
        escalation = True
    if csat is not None and csat <= 2:
        escalation = True
        # bump priority when CSAT is low
        priority_res['priority'] = 'High'
        priority_res['reason'] = (priority_res.get('reason', '') + ' | escalated due to low CSAT').strip(' |')
        priority_source = 'csat'

    # ticket status handling (edge case)
    ticket_status = (row.get('Ticket Status') or row.get('ticket_status') or '').strip()
    already_closed = False
    if ticket_status.lower() in ('closed', 'resolved', 'cancelled'):
        already_closed = True
        # do not escalate closed tickets
        escalation = False
        priority_res['priority'] = 'Low'
        priority_res['reason'] = 'ticket already closed (from CSV)'
        priority_source = 'csv-status'

    suggested = generate_response(row, entities, faqs, escalation)

    reasoning = (
        f"department: {dept['department']} ({dept['reason']}); "
        f"priority: {priority_res['priority']} ({priority_res['reason']}); "
        f"priority_source: {priority_source}; "
        f"sentiment: {sent['sentiment']} ({sent['reason']}); "
        f"entities: {list(entities.keys())}; "
        f"vip: {vip_customer}; secondary_departments: {dept.get('secondary', [])}; "
        f"ticket_status: {ticket_status}; already_closed: {already_closed}"
    )

    decision = {
        'ticket_id': ticket_id,
        'department': dept['department'],
        'secondary_departments': dept.get('secondary', []),
        'priority': priority_res['priority'],
        'priority_source': priority_source,
        'sentiment': sent['sentiment'],
        'entities': entities,
        'suggested_response': suggested,
        'escalation_required': escalation,
        'vip_customer': vip_customer,
        'ticket_status': ticket_status,
        'already_closed': already_closed,
        'reasoning': reasoning,
    }
    try:
        log_decision(ticket_id, decision)
    except Exception:
        pass

    return decision


def stream_process(path: str, limit: int = None):
    with open(path, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        count = 0
        for row in reader:
            out = process_ticket(row)
            print(json.dumps(out, ensure_ascii=False))
            count += 1
            if limit and count >= limit:
                break


SAMPLE_CSV = 'dataset/customer_support_tickets.csv'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--file', help='path to tickets CSV')
    parser.add_argument('--limit', type=int, default=5)
    parser.add_argument('--sample', action='store_true', help='use bundled sample CSV')
    args = parser.parse_args()

    path = None
    if args.sample:
        path = SAMPLE_CSV
    elif args.file:
        path = args.file
    else:
        print('Specify --sample or --file <path>')
        return

    stream_process(path, limit=args.limit)


if __name__ == '__main__':
    main()
