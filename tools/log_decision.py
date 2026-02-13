import json
from datetime import datetime

LOG_FILE = 'logs/decisions.log'


def log_decision(ticket_id: str, decision: dict) -> None:
    """Append a JSON line containing reasoning for audit.
    """
    entry = {
        'timestamp': datetime.utcnow().isoformat() + 'Z',
        'ticket_id': ticket_id,
        'decision': decision
    }
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(json.dumps(entry) + "\n")
    except Exception:
        # keep logging best-effort and don't fail the agent
        pass
