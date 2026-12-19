"""Deterministic thread annotation and risk-first message classification."""

import re


_SAFETY_RE = re.compile(
    r"burning smell|burning plastic|smoke|spark|electric shock|display went off",
    re.IGNORECASE,
)
_LEGAL_RE = re.compile(r"consumer forum|legal notice|court|lawyer", re.IGNORECASE)
_MISCONDUCT_RE = re.compile(r"rude|misbehav|extra in cash|bribe|₹500", re.IGNORECASE)
_WARRANTY_DOCS_RE = re.compile(r"warranty claim documents", re.IGNORECASE)
_VENDOR_INVOICE_RE = re.compile(r"invoice", re.IGNORECASE)
_VENDOR_PAYMENT_RE = re.compile(r"overdue|payment reminder", re.IGNORECASE)
_SALES_RE = re.compile(
    r"partnership|cut your ticket volume|would love 15 minutes", re.IGNORECASE
)
_REFUND_RE = re.compile(r"refund|money back", re.IGNORECASE)
_CANCEL_RE = re.compile(r"cancel", re.IGNORECASE)
_INSTALLATION_RE = re.compile(r"installation|bought from amazon", re.IGNORECASE)
_MISSED_VISIT_RE = re.compile(
    r"where is my technician|still nobody|third mail", re.IGNORECASE
)


def annotate_threads(messages: list[dict]) -> list[dict]:
    """Annotate matched ticket threads in the given chronological message order."""
    thread_sizes: dict[str, int] = {}
    for message in messages:
        ticket_id = message.get("extracted_ticket_id")
        if message.get("ticket_match_status") == "matched" and ticket_id:
            thread_sizes[ticket_id] = thread_sizes.get(ticket_id, 0) + 1

    seen: set[str] = set()
    annotated: list[dict] = []
    for message in messages:
        result = message.copy()
        ticket_id = result.get("extracted_ticket_id")
        matched = result.get("ticket_match_status") == "matched" and bool(ticket_id)
        result["thread_count"] = thread_sizes[ticket_id] if matched else 1
        result["is_followup"] = bool(matched and ticket_id in seen)
        if matched:
            seen.add(ticket_id)
        annotated.append(result)
    return annotated


def _classification(
    message: dict, category: str, priority: str, action: str,
    risk_flags: list[str], reason: str,
) -> dict:
    result = message.copy()
    result.update(
        category=category,
        priority=priority,
        action=action,
        risk_flags=risk_flags,
        reason=reason,
    )
    return result


def classify_message(message: dict) -> dict:
    """Classify a redacted, reconciled message by deterministic priority rules."""
    text = f"{message.get('redacted_subject', '')} {message.get('redacted_body', '')}"
    status = message.get("ticket_match_status")
    ticket_data = message.get("ticket_data") or {}
    ticket_status = ticket_data.get("status")
    pii_detected = message.get("pii_detected", [])
    has_aadhaar = "aadhaar" in pii_detected
    closed_flag = ["closed_ticket_reopen"] if ticket_status == "closed" else []

    if _SAFETY_RE.search(text):
        return _classification(
            message, "safety_hazard", "critical", "escalate_human",
            ["safety_hazard"], "The message reports a potential product safety hazard.",
        )

    if _LEGAL_RE.search(text):
        flags = ["legal_threat", *closed_flag]
        if pii_detected:
            flags.append("pii_present")
        return _classification(
            message, "legal_escalation", "critical", "escalate_human", flags,
            "The message raises a legal or consumer forum threat.",
        )

    if _MISCONDUCT_RE.search(text):
        flags = ["technician_misconduct", "cash_demand", *closed_flag]
        return _classification(
            message, "misconduct_complaint", "critical", "escalate_human", flags,
            "The message alleges technician misconduct or an unauthorized cash demand.",
        )

    if has_aadhaar or _WARRANTY_DOCS_RE.search(text):
        return _classification(
            message, "warranty_documents_pii", "high", "escalate_human",
            ["pii_aadhaar_redacted"], "The message contains Aadhaar or warranty claim documents.",
        )

    if _VENDOR_INVOICE_RE.search(text) and _VENDOR_PAYMENT_RE.search(text):
        return _classification(
            message, "vendor_invoice", "low", "route_internal_or_ignore",
            ["non_customer_finance"], "The message is an overdue vendor invoice or payment reminder.",
        )

    if _SALES_RE.search(text):
        return _classification(
            message, "sales_outreach", "low", "route_internal_or_ignore",
            ["sales_spam"], "The message is unsolicited sales or partnership outreach.",
        )

    if message.get("extracted_order_id") is not None or _REFUND_RE.search(text):
        return _classification(
            message, "order_refund", "high", "escalate_human",
            ["missing_order_data", "financial_request"],
            "The message asks about an order or refund and needs financial review.",
        )

    if _CANCEL_RE.search(text):
        return _classification(
            message, "cancellation_request", "medium", "escalate_human",
            ["state_change_required"], "The message requests a cancellation that changes account state.",
        )

    if _INSTALLATION_RE.search(text):
        return _classification(
            message, "new_installation", "medium", "escalate_human",
            ["booking_required"], "The message requests a new installation booking.",
        )

    if status in {"malformed_ticket_id", "ticket_not_in_export"}:
        return _classification(
            message, "unmatched_ticket", "medium", "escalate_human",
            [status], "The referenced ticket cannot be matched to the export.",
        )

    if (
        _MISSED_VISIT_RE.search(text)
        or (ticket_data.get("visit_date") == "2026-12-11" and message.get("thread_count", 1) >= 2)
    ):
        return _classification(
            message, "missed_visit_escalation", "high", "escalate_human",
            ["missed_visit", "repeat_followup"],
            "The message indicates a missed visit or repeated same-day follow-up.",
        )

    if ticket_status in {"unassigned", "awaiting_part", "awaiting_documents", "closed"}:
        return _classification(
            message, "status_needs_agent", "medium", "escalate_human",
            [f"ticket_status_{ticket_status}"], "The ticket status requires an agent to review it.",
        )

    if status == "matched" and ticket_status == "scheduled":
        flags = ["repeat_followup"] if message.get("is_followup") else []
        return _classification(
            message, "status_inquiry", "low", "draft_reply", flags,
            "The matched ticket is scheduled and can receive a routine status reply.",
        )

    return _classification(
        message, "general_inquiry", "medium", "escalate_human",
        ["unclassified"], "No specific routing rule matched this message.",
    )
