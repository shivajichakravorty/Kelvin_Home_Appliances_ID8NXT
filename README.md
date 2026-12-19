# Kelvin Home Appliances — Inbox Triage & Draft-Reply Queue

A deterministic, zero-AI Python pipeline that processes a 24-email support inbox against a 13-ticket field-service export, redacts sensitive PII before any downstream step, and produces a human-review queue instead of sending unreviewed auto-replies.

Built using Python's standard library only (`json`, `re`, `pathlib`)—no external APIs, no model calls, and no API keys required.

---

## Quick Start (One Command)

```bash
python3 main.py
```

This runs the full pipeline end to end on `data/sample_inbox.json` and writes:
- `output/triage_results.json` — structured JSON output for all 24 emails (`m01`–`m24`), containing only redacted subject/body text
- `output/review_queue.md` — summary counts, duplicate thread alerts, data gaps noticed, and a 24-row review table for Customer Operations

### Triage Output Summary (24 Emails)

| Metric | Breakdown |
|---|---|
| **Actions** | `draft_reply`: **7** · `escalate_human`: **15** · `route_internal_or_ignore`: **2** |
| **Priorities** | `critical`: **3** · `high`: **6** · `medium`: **6** · `low`: **9** |
| **Ticket Reconciliation** | `matched`: **16** · `no_ticket_id`: **6** · `malformed_ticket_id`: **1** (`SR-4011`) · `ticket_not_in_export`: **1** (`SR-40160`) |
| **Duplicate Threads** | `SR-40112`: **3** messages (`m01`, `m07`, `m15`) · `SR-40099`: **2** messages (`m12`, `m22`) |
| **PII Redacted** | `m03` (phone → `[PHONE_REDACTED]`) · `m08` (Aadhaar → `[AADHAAR_REDACTED]`) |

---

## Run Tests

Create a local virtual environment, install `pytest`, and run the guardrail suite (`pytest.ini` configures `pythonpath = .` so `src` imports cleanly):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pytest
pytest -v
```

All **5 guardrail tests** in `tests/test_triage.py` pass locally (verified on Python 3.15.3, pytest 9.2.0):
1. **No silent drops / schema integrity:** Exactly 24 unique records (`m01`–`m24`) and exact `7 / 15 / 2` action counts.
2. **Zero PII leakage:** No raw Aadhaar patterns or unredacted phone numbers appear in `output/triage_results.json` or `output/review_queue.md`.
3. **High-risk escalation:** Safety hazards (`m11`), legal threats (`m03`), technician misconduct (`m20`), Aadhaar PII (`m08`), and unverified refunds (`m02`, `m18`) never route to `draft_reply`.
4. **Ticket normalization & no guessing:** Hinglish `sr 40133` normalizes to `SR-40133` (`matched`), while `SR-4011` (`malformed_ticket_id`) and `SR-40160` (`ticket_not_in_export`) escalate instead of guessing.
5. **Duplicate thread grouping:** `SR-40112` (3 messages) and `SR-40099` (2 messages) are grouped with follow-ups accurately flagged.

---

## Project Structure

```text
.
├── main.py                     # Single entry point to run the pipeline
├── client_note.md              # Under-one-page launch recommendation for Head of Customer Ops
├── pytest.ini                  # Configures pythonpath = . for pytest discovery
├── data/
│   └── sample_inbox.json       # Synthetic 24-email inbox & 13-ticket export
├── src/
│   ├── pipeline.py             # Orchestrates all stages and writes output files
│   ├── redactor.py             # Strips Aadhaar and Indian phone numbers before downstream use
│   ├── extractor.py            # Extracts/normalizes SR-##### & KH-##### IDs without guessing
│   ├── classifier.py           # Annotates duplicate threads and applies risk-first routing
│   └── drafter.py              # Builds grounded drafts from verified ticket fields (incl. Hinglish m24)
├── tests/
│   └── test_triage.py          # 5 guardrail tests for highest-risk failure modes
└── output/
    ├── triage_results.json     # Structured triage output (generated)
    └── review_queue.md         # Human-readable ops review queue (generated)
```

---

## Key Note for the Client

See [`client_note.md`](client_note.md) for the full recommendation sent to the Head of Customer Operations. In short: **do not auto-reply to everything by Monday.** Thursday's 24-email sample includes a microwave burning smell (`m11`), a consumer forum threat on a closed ticket (`m03`), an alleged ₹500 cash demand (`m20`), plaintext Aadhaar PII (`m08`), missing order/refund data (`m02`, `m18`), a malformed ticket ID (`SR-4011`), a ticket missing from the 07:00 export (`SR-40160`), and non-customer mail (`m06`, `m16`). Launch Monday in **Draft/Triage Mode** first.

---

## Running at 1,800 Emails/Week (Scale & Review Loop)

- **Infrastructure & cost (~7,800 emails/month):** The volume is small (~260 emails/day). Keep the deterministic Python guardrails in front and add a small containerized worker + Postgres (~$15–$35/month), live read-only helpdesk/ticket/order API integrations, and a budget-tier LLM only for ambiguous phrasing or draft polishing (~$2–$6/month in API costs at typical token volumes).
- **Review & trust loop:** Route emails into three helpdesk queues (**Priority/Escalate**, **Draft Ready**, **Auto-Routed/Low-Noise**). Log whether agents send drafts as-is, edit them, or override the action. Track **zero missed criticals** and **>90% unedited draft acceptance** over two weeks before considering narrow auto-send for verified, first-touch `scheduled` status checks only.

---

## One Thing I'd Change

If I had another day, I would **replace the hard-coded keyword rules and static `07:00` ticket export with live ticket/order lookups plus a lightweight LLM classifier behind the same deterministic guardrails**. Regex and keyword rules are fast, auditable, and safe for this 24-email sample, but they are brittle on unseen phrasing, messy Hinglish complaints, and multi-issue emails. Keeping PII redaction and hard escalation checks in front while using a small model only for nuanced intent classification and draft phrasing would generalize cleanly to 1,800 emails/week without sacrificing safety.
