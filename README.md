# Customer Support Ticket Routing Agent

Simple, rule-based multi-tool AI agent for routing and drafting replies to customer support tickets.

## What this does ✅
- Classifies tickets to a department (Billing, Technical, Sales, General)
- Assesses priority (Low / Medium / High)
- Extracts entities (error codes, versions, product, account id)
- Detects sentiment (Frustrated / Neutral / Satisfied)
- Searches a small FAQ DB for quick suggestions
- Generates a short, empathetic draft response
- Logs decisions for audit

## Project structure
- `agent/support_agent.py` — main orchestrator (process a CSV or sample)
- `tools/` — modular tool implementations (classification, extraction, response, logging)
- `dataset/` — sample CSV included
- `logs/decisions.log` — append-only audit log (created when agent runs)

## Quick start (Windows)
1. Open terminal in project root
2. Run the sample processor:
   python agent/support_agent.py --sample --limit 5

3. To process your CSV:
   python agent/support_agent.py --file path/to/customer_support_tickets.csv --limit 20

## Output
Each processed ticket is printed as a JSON object with keys:
`ticket_id`, `department`, `priority`, `sentiment`, `entities`, `suggested_response`, `escalation_required`, `reasoning`.

## Design notes (kept intentionally simple)
- No external ML or classification APIs used — everything is rule-based so behaviour is transparent and easy to tweak.
- Modular `tools/` so you can replace any component (e.g., swap in an ML classifier) without changing orchestration.
- Suitable as a baseline for evaluation and incremental improvement.

## Next enhancements (ideas)
- Add unit tests for tools
- Replace rule-based classifier with a small scikit-learn model trained on your CSV
- Add prioritization rules for VIP customers (implemented)
- Multi-issue detection and secondary-department flag (implemented)
- Add better entity extraction with spaCy if needed

## License
MIT — adapt freely for your project.
