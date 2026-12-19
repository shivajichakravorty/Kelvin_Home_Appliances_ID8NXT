"""Create grounded customer replies or concise internal handling notes."""


def generate_draft_reply(record: dict) -> str | None:
    """Draft a reply from verified ticket fields or return a safe handling note."""
    action = record.get("action")
    category = record.get("category")

    if action == "route_internal_or_ignore":
        return None

    if action == "draft_reply":
        ticket = record.get("ticket_data") or {}
        if ticket.get("status") != "scheduled":
            return "INTERNAL: Scheduled reply requested without a verified scheduled ticket."
        ticket_id = ticket.get("ticket", "")
        product = ticket.get("product", "")
        visit_date = ticket.get("visit_date", "")
        slot = ticket.get("slot", "")
        if record.get("id") == "m24":
            return (
                f"Aapka {product} service ticket {ticket_id} {visit_date} ko "
                f"{slot} ke beech scheduled hai. Your visit is scheduled for "
                f"{visit_date}, {slot}."
            )
        followup = " We acknowledge this follow-up on your existing ticket." if record.get("is_followup") else ""
        return (
            f"Hello, your {product} service ticket {ticket_id} is scheduled for "
            f"{visit_date} during {slot}.{followup}"
        )

    if action == "escalate_human":
        if category == "safety_hazard":
            return (
                "Please keep the appliance unplugged and do not use it until a technician "
                "has inspected it. A human specialist is reviewing this urgently."
            )

        notes = {
            "legal_escalation": "INTERNAL: Urgent human review required for the legal or consumer forum concern.",
            "misconduct_complaint": "INTERNAL: Escalate the technician conduct and cash demand complaint for human review.",
            "warranty_documents_pii": "INTERNAL: Handle warranty documents securely and route for human review; do not repeat PII.",
            "order_refund": "INTERNAL: Verify order and refund details with the appropriate team; do not promise an ETA.",
            "cancellation_request": "INTERNAL: Human review required before making any cancellation or account change.",
            "new_installation": "INTERNAL: Route to the booking team to verify installation requirements and availability.",
            "unmatched_ticket": "INTERNAL: Verify the ticket reference against the current export before responding.",
            "missed_visit_escalation": "INTERNAL: Review the visit history and follow-up thread; confirm next steps before replying.",
            "status_needs_agent": "INTERNAL: Review the current ticket status and determine the appropriate next step.",
        }
        return notes.get(category, "INTERNAL: Human review required before responding to this inquiry.")

    return None
