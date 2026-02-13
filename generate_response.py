from datetime import datetime


def generate_response(ticket: dict, entities: dict, faq_suggestions: list, escalation: bool) -> str:
    """Create a short, personalized draft response for the customer.
    Keep tone empathetic and actionable.
    """
    name = ticket.get('Customer Name') or ticket.get('customer_name') or 'Customer'
    subj = ticket.get('Ticket Subject') or ticket.get('ticket_subject') or ''

    lines = []
    lines.append(f"Dear {name},")

    # empathy + acknowledgement
    if entities.get('issue_types') and len(entities.get('issue_types')) > 1:
        lines.append(f"Thanks for reporting multiple issues ({', '.join(entities['issue_types'])}). I understand how frustrating this must be — we're taking this seriously.")
    elif entities.get('issue_type'):
        lines.append(f"Thanks for letting us know about the {entities['issue_type'].lower()}. I understand how disruptive this is — I'm sorry for the trouble.")
    else:
        lines.append("Thanks for contacting us — I understand the issue and I will help.")

    # quick diagnostics / next step
    if entities.get('error_code'):
        lines.append(f"I see the error code {entities['error_code']}. Our team will investigate this specific error immediately.")
    elif entities.get('product'):
        lines.append(f"I've flagged this for the {entities['product']} team to review.")
    else:
        lines.append("I'll route this to the right team for a closer look.")

    # FAQ suggestion
    if faq_suggestions:
        lines.append(f"In the meantime, you may find this helpful: {faq_suggestions[0]['question']} — {faq_suggestions[0]['answer']}")

    # escalation note
    if escalation:
        lines.append("I've escalated this to our senior support team and you should hear from us within 2 hours.")
    else:
        lines.append("We'll respond with an update within the next 24 hours.")

    lines.append("If you have any additional details (screenshots, account ID), please reply to this message.")
    lines.append("Best regards,\nSupport Team")

    return '\n\n'.join(lines)
