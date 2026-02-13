# small in-memory FAQ database and simple keyword search
FAQ_DB = [
    {"id": "faq_001", "question": "How do I reset my password?", "answer": "Go to Settings → Account → Reset password. If you cannot access your account, contact support."},
    {"id": "faq_002", "question": "How to get a refund?", "answer": "Refunds are processed within 5-7 business days after approval. Provide your order ID and reason."},
    {"id": "faq_003", "question": "What are pricing tiers for Enterprise?", "answer": "Enterprise pricing is custom — we will connect you with Sales for a tailored quote."},
    {"id": "faq_004", "question": "Why does the export feature fail?", "answer": "Large files may exceed limits; try splitting files or check the latest patch v2.3.2."}
]


def search_faq(text: str, top_n: int = 1) -> list:
    """Return up to top_n FAQ entries that match keywords in text.
    Very small, rule-based matching for demo purposes.
    """
    t = text.lower()
    hits = []
    for entry in FAQ_DB:
        q = entry['question'].lower()
        a = entry['answer'].lower()
        score = 0
        for token in ['password', 'reset', 'refund', 'pricing', 'price', 'export', 'file', 'refund']:
            if token in t and token in (q + a):
                score += 1
        if score > 0:
            hits.append((score, entry))

    hits.sort(key=lambda x: x[0], reverse=True)
    return [h[1] for h in hits[:top_n]]
