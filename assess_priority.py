import re


def assess_priority(text: str, sentiment: str = 'Neutral') -> dict:
    """Determine urgency using simple heuristics.
    Returns {priority, reason}.
    """
    t = text.lower()

    # explicit signals
    if re.search(r'critical|urgent|asap|immediately|this is urgent|locked out', t):
        return {'priority': 'High', 'reason': 'explicit urgent/critical wording found'}

    # payment failures or account lock -> high
    if re.search(r'payment failed|payment failure|error [A-Z]{2,}-\d+|account locked|locked out', t):
        return {'priority': 'High', 'reason': 'payment/account lock signals'}

    # contains words that indicate repeated attempts
    if re.search(r'this is the (third|3rd)|again|still not', t):
        return {'priority': 'High', 'reason': 'customer indicates repeated/unresolved attempts'}

    # sentiment-based bump
    if sentiment == 'Frustrated' and re.search(r'error|failed|not working', t):
        return {'priority': 'High', 'reason': 'frustrated customer + technical/payment signal'}

    # moderate signals
    if re.search(r'can you|please help|question|pricing', t):
        return {'priority': 'Medium', 'reason': 'general customer request/pricing inquiry'}

    return {'priority': 'Low', 'reason': 'no urgency indicators found'}
