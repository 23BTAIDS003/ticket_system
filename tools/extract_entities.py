import re

PRODUCTS = ['GoPro Hero', 'Pro Plan', 'Enterprise', 'Export feature', 'Subscription']


def extract_entities(text: str) -> dict:
    """Extract structured entities and detect multiple issue types.
    Returns a dict of found entities and an `issue_types` list when multiple issues are present.
    """
    entities = {}

    # Error codes like PAY-403, ERR1234
    m = re.search(r'([A-Z]{2,}-\d{2,4})', text)
    if m:
        entities['error_code'] = m.group(1)

    # Version numbers
    m = re.search(r'v?\d+\.\d+(?:\.\d+)?', text, re.I)
    if m:
        entities['version'] = m.group(0)

    # File sizes
    m = re.search(r'(\d+\s?MB|GB)', text, re.I)
    if m:
        entities['file_size'] = m.group(0)

    # Product name (naive match)
    for p in PRODUCTS:
        if p.lower() in text.lower():
            entities.setdefault('product', p)
            break

    # Account IDs (simple heuristic)
    m = re.search(r'account\s*(?:id|#)?:?\s*([A-Za-z0-9\-]{4,30})', text, re.I)
    if m:
        entities['account_id'] = m.group(1)

    # Detect possible issue types (allow multiple)
    issue_types = []
    if re.search(r'payment|refund|charge|billing', text, re.I):
        issue_types.append('Payment Failure')
    if re.search(r'crash|error|bug|not working|failed|timeout|exception', text, re.I):
        issue_types.append('Technical Bug')
    if re.search(r'cancel|cancellation|refund', text, re.I):
        # avoid duplicate 'refund' label if already added as payment
        if 'Cancellation/Refund' not in issue_types:
            issue_types.append('Cancellation/Refund')
    if re.search(r'price|pricing|cost|quote', text, re.I):
        issue_types.append('Pricing/Inquiry')
    if re.search(r'account\s+locked|locked out|access', text, re.I):
        issue_types.append('Account Access')

    if issue_types:
        entities['issue_types'] = issue_types
        # keep a primary issue_type (first detected) for backwards compatibility
        entities['issue_type'] = issue_types[0]

    return entities
