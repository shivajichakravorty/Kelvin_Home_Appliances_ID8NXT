"""Extract support ticket and order references and reconcile tickets."""

import re


_TICKET_ID_RE = re.compile(r"\bSR(?:[ -]?)(\d+)\b", re.IGNORECASE)
_ORDER_ID_RE = re.compile(r"\bKH(?:[ -]?)(\d+)\b", re.IGNORECASE)


def extract_ticket_id(text: str) -> str | None:
    """Return the first ticket reference normalized as ``SR-<digits>``."""
    match = _TICKET_ID_RE.search(text)
    return f"SR-{match.group(1)}" if match else None


def extract_order_id(text: str) -> str | None:
    """Return the first order reference normalized as ``KH-<digits>``."""
    match = _ORDER_ID_RE.search(text)
    return f"KH-{match.group(1)}" if match else None


def reconcile_ticket(message: dict, tickets_index: dict[str, dict]) -> dict:
    """Reconcile identifiers found only in a message's redacted text fields."""
    text = message.get("redacted_subject", "") + " " + message.get("redacted_body", "")
    ticket_id = extract_ticket_id(text)
    order_id = extract_order_id(text)

    if ticket_id is None:
        status = "no_ticket_id"
        ticket_data = None
    elif len(ticket_id.removeprefix("SR-")) != 5:
        status = "malformed_ticket_id"
        ticket_data = None
    elif ticket_id in tickets_index:
        status = "matched"
        ticket_data = tickets_index[ticket_id]
    else:
        status = "ticket_not_in_export"
        ticket_data = None

    result = message.copy()
    result.update(
        extracted_ticket_id=ticket_id,
        extracted_order_id=order_id,
        ticket_match_status=status,
        ticket_data=ticket_data,
    )
    return result
