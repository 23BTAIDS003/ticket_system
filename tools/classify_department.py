import re

DEPARTMENT_KEYWORDS = {
    'Billing': ['payment', 'invoice', 'billing', 'refund', 'charge', 'pay', 'payment failed', 'subscription', 'cancel'],
    'Technical': ['crash', 'error', 'bug', 'issue', 'failed', 'timeout', 'lock', 'locked out', 'not working', 'stack trace', 'exception'],
    'Sales': ['pricing', 'cost', 'price', 'quote', 'enterprise', 'plan', 'upgrade', 'pricing inquiry', 'trial'],
    'General': ['question', 'help', 'support', 'info', 'information']
}


def classify_department(text: str) -> dict:
    """Route ticket text to a department using simple keyword rules.
    Returns {department, reason, secondary} where `secondary` lists other candidate departments.
    """
    t = text.lower()
    scores = {k: 0 for k in DEPARTMENT_KEYWORDS}

    for dept, kws in DEPARTMENT_KEYWORDS.items():
        for kw in kws:
            if kw in t:
                scores[dept] += 1

    # fallback: look for explicit words
    if re.search(r'payment|pay|invoice|refund', t):
        chosen = 'Billing'
    else:
        chosen = max(scores, key=lambda k: scores[k])

    # secondary departments = any with non-zero score except the chosen one
    secondary = [d for d, s in scores.items() if s > 0 and d != chosen]

    reason = f"matched keywords; scores={scores}" if any(scores.values()) else "no strong keyword match; defaulted to General"
    if chosen == 'General' and scores['General'] == 0:
        reason = 'no keywords matched — default General'

    return {'department': chosen, 'reason': reason, 'secondary': secondary}
