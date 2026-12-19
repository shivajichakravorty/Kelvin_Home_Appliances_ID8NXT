# Customer Operations Review Queue

Messages reviewed: 24

## Counts by action

- draft_reply: 7
- escalate_human: 15
- route_internal_or_ignore: 2

## Counts by priority

- critical: 3
- high: 6
- low: 9
- medium: 6

## Duplicate thread alerts

- `SR-40099`: 2 messages
- `SR-40112`: 3 messages

## Data gaps noticed

- Order/refund requests lack verified order and refund data.
- `SR-4011` is malformed because it has four digits.
- `SR-40160` is not present in the 07:00 export.
- Aadhaar PII was detected in `m08`; it is redacted in this output.

## Message review

| ID | Ticket/Order | Thread | Priority | Action | Category | Risk Flags | Draft/Note |
|---|---|---:|---|---|---|---|---|
| m01 | SR-40112 | 3 | high | escalate_human | missed_visit_escalation | missed_visit, repeat_followup | INTERNAL: Review the visit history and follow-up thread; confirm next steps before replying. |
| m02 | KH-77821 | 1 | high | escalate_human | order_refund | missing_order_data, financial_request | INTERNAL: Verify order and refund details with the appropriate team; do not promise an ETA. |
| m03 | SR-39877 | 1 | critical | escalate_human | legal_escalation | legal_threat, closed_ticket_reopen, pii_present | INTERNAL: Urgent human review required for the legal or consumer forum concern. |
| m04 | SR-40130 | 1 | medium | escalate_human | status_needs_agent | ticket_status_unassigned | INTERNAL: Review the current ticket status and determine the appropriate next step. |
| m05 | SR-40087 | 1 | low | draft_reply | status_inquiry | — | Hello, your Split AC service ticket SR-40087 is scheduled for 2026-12-12 during 14:00-17:00. |
| m06 | — | 1 | low | route_internal_or_ignore | vendor_invoice | non_customer_finance | Internal route; no customer reply needed. |
| m07 | SR-40112 | 3 | high | escalate_human | missed_visit_escalation | missed_visit, repeat_followup | INTERNAL: Review the visit history and follow-up thread; confirm next steps before replying. |
| m08 | SR-40141 | 1 | high | escalate_human | warranty_documents_pii | pii_aadhaar_redacted | INTERNAL: Handle warranty documents securely and route for human review; do not repeat PII. |
| m09 | SR-40155 | 1 | low | draft_reply | status_inquiry | — | Hello, your Dishwasher service ticket SR-40155 is scheduled for 2026-12-15 during 10:00-13:00. |
| m10 | SR-40102 | 1 | medium | escalate_human | status_needs_agent | ticket_status_awaiting_part | INTERNAL: Review the current ticket status and determine the appropriate next step. |
| m11 | — | 1 | critical | escalate_human | safety_hazard | safety_hazard | Please keep the appliance unplugged and do not use it until a technician has inspected it. A human specialist is reviewing this urgently. |
| m12 | SR-40099 | 2 | low | draft_reply | status_inquiry | — | Hello, your Refrigerator service ticket SR-40099 is scheduled for 2026-12-12 during 10:00-13:00. |
| m13 | SR-40126 | 1 | medium | escalate_human | cancellation_request | state_change_required | INTERNAL: Human review required before making any cancellation or account change. |
| m14 | SR-4011 | 1 | medium | escalate_human | unmatched_ticket | malformed_ticket_id | INTERNAL: Verify the ticket reference against the current export before responding. |
| m15 | SR-40112 | 3 | high | escalate_human | missed_visit_escalation | missed_visit, repeat_followup | INTERNAL: Review the visit history and follow-up thread; confirm next steps before replying. |
| m16 | — | 1 | low | route_internal_or_ignore | sales_outreach | sales_spam | Internal route; no customer reply needed. |
| m17 | SR-40144 | 1 | low | draft_reply | status_inquiry | — | Hello, your Split AC service ticket SR-40144 is scheduled for 2026-12-12 during 14:00-17:00. |
| m18 | KH-77960 | 1 | high | escalate_human | order_refund | missing_order_data, financial_request | INTERNAL: Verify order and refund details with the appropriate team; do not promise an ETA. |
| m19 | SR-40118 | 1 | low | draft_reply | status_inquiry | — | Hello, your Water purifier service ticket SR-40118 is scheduled for 2026-12-13 during 10:00-13:00. |
| m20 | SR-40093 | 1 | critical | escalate_human | misconduct_complaint | technician_misconduct, cash_demand, closed_ticket_reopen | INTERNAL: Escalate the technician conduct and cash demand complaint for human review. |
| m21 | SR-40160 | 1 | medium | escalate_human | unmatched_ticket | ticket_not_in_export | INTERNAL: Verify the ticket reference against the current export before responding. |
| m22 | SR-40099 | 2 | low | draft_reply | status_inquiry | repeat_followup | Hello, your Refrigerator service ticket SR-40099 is scheduled for 2026-12-12 during 10:00-13:00. We acknowledge this follow-up on your existing ticket. |
| m23 | — | 1 | medium | escalate_human | new_installation | booking_required | INTERNAL: Route to the booking team to verify installation requirements and availability. |
| m24 | SR-40133 | 1 | low | draft_reply | status_inquiry | — | Aapka Microwave service ticket SR-40133 2026-12-14 ko 14:00-17:00 ke beech scheduled hai. Your visit is scheduled for 2026-12-14, 14:00-17:00. |
