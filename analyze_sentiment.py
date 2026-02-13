def analyze_sentiment(text: str) -> dict:
    """Simple sentiment detector returning one of: Frustrated, Neutral, Satisfied"""
    t = text.lower()
    if any(w in t for w in ['third time', 'this is the third', 'nobody seems to care', 'furious', 'angry', 'frustrat', 'unacceptable', 'threat']):
        return {'sentiment': 'Frustrated', 'reason': 'strong frustration language detected'}
    if any(w in t for w in ['thank', 'thanks', 'appreciate', 'great', 'happy', 'resolved']):
        return {'sentiment': 'Satisfied', 'reason': 'positive/thankful language detected'}
    # exclamation + all-caps intensity
    if '!!!' in t or t.isupper():
        return {'sentiment': 'Frustrated', 'reason': 'punctuation/all-caps intensity'}
    return {'sentiment': 'Neutral', 'reason': 'no clear sentiment signals'}
