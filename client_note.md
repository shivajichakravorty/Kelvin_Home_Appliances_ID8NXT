# To: Head of Customer Operations, Kelvin Home Appliances

## Inbox triage pilot: launch recommendation

I built a deterministic triage pipeline and grounded draft-reply queue for all 24 emails (**7** ready-to-review drafts, **15** human escalations, **2** non-support items). It sends no replies automatically. PII (Aadhaar and phone numbers) is redacted before extraction, reconciliation, classification, or drafting. All 5 guardrail tests in `tests/test_triage.py` pass locally via `pytest -v` inside `.venv` (Python 3.15.3, pytest 9.2.0).

I recommend against “auto-reply to everything by Monday.” Thursday’s sample includes cases that require human judgment:

- **Safety, legal, and misconduct:** `m11` reports a microwave burning smell; `m03` threatens a consumer forum on closed ticket `SR-39877`; `m20` alleges a ₹500 cash demand on closed ticket `SR-40093`.
- **Sensitive data:** `m08` includes Aadhaar PII in plaintext.
- **Data gaps:** Refunds in `m02` and `m18` lack order/refund data, `SR-4011` is malformed, and `SR-40160` is missing from the 07:00 export.
- **Non-customer mail:** `m06` is an overdue vendor invoice and `m16` is a cold sales pitch.

**Recommended next steps:** Launch Monday in **Draft/Triage Mode** so your three agents review every proposed reply and routed item. Connect live ticket lookup, the order/refund system, and current SOP documents next. After two weeks of high approval rates and zero missed critical escalations, consider narrow auto-replies only for verified, read-only status checks.
