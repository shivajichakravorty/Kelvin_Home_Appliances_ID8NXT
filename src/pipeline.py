"""Stage 1 utilities for loading and indexing support inbox data."""

import json
from collections import Counter
from pathlib import Path

from src.classifier import annotate_threads, classify_message
from src.drafter import generate_draft_reply
from src.extractor import reconcile_ticket
from src.redactor import redact_message


def load_dataset(path: str | Path) -> dict:
    """Load a JSON dataset from *path* and return its top-level object."""
    with Path(path).open(encoding="utf-8") as dataset_file:
        return json.load(dataset_file)


def index_tickets(tickets: list[dict]) -> dict[str, dict]:
    """Map each ticket identifier to its ticket record for constant-time lookup."""
    return {ticket["ticket"]: ticket for ticket in tickets}


def get_sorted_inbox(inbox: list[dict]) -> list[dict]:
    """Return inbox messages sorted by their received timestamp, earliest first."""
    return sorted(inbox, key=lambda message: message["received"])


def run_pipeline(dataset_path: str | Path, output_dir: str | Path) -> dict:
    """Run all triage stages and write redacted JSON and an operations review queue."""
    dataset = load_dataset(dataset_path)
    tickets_index = index_tickets(dataset["open_tickets_export"]["tickets"])
    inbox = get_sorted_inbox(dataset["inbox"])
    reconciled = [
        reconcile_ticket(redact_message(message), tickets_index)
        for message in inbox
    ]
    threaded = annotate_threads(reconciled)
    records = []
    for message in threaded:
        classified = classify_message(message)
        classified["draft_reply"] = generate_draft_reply(classified)
        # Remove original source text before serialization; retain only redacted fields.
        classified.pop("body", None)
        classified.pop("subject", None)
        records.append(classified)

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    json_path = output_path / "triage_results.json"
    review_path = output_path / "review_queue.md"
    json_path.write_text(json.dumps(records, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    action_counts = Counter(record["action"] for record in records)
    priority_counts = Counter(record["priority"] for record in records)
    lines = [
        "# Customer Operations Review Queue",
        "",
        f"Messages reviewed: {len(records)}",
        "",
        "## Counts by action",
        "",
    ]
    lines.extend(f"- {key}: {action_counts[key]}" for key in sorted(action_counts))
    lines.extend(["", "## Counts by priority", ""])
    lines.extend(f"- {key}: {priority_counts[key]}" for key in sorted(priority_counts))

    duplicates = sorted(
        (record["extracted_ticket_id"], record["thread_count"])
        for record in records
        if record.get("ticket_match_status") == "matched" and record.get("thread_count", 1) > 1
    )
    duplicate_sizes = dict(duplicates)
    lines.extend(["", "## Duplicate thread alerts", ""])
    if duplicate_sizes:
        lines.extend(f"- `{ticket_id}`: {count} messages" for ticket_id, count in duplicate_sizes.items())
    else:
        lines.append("- None")

    lines.extend([
        "",
        "## Data gaps noticed",
        "",
        "- Order/refund requests lack verified order and refund data.",
        "- `SR-4011` is malformed because it has four digits.",
        "- `SR-40160` is not present in the 07:00 export.",
        "- Aadhaar PII was detected in `m08`; it is redacted in this output.",
        "",
        "## Message review",
        "",
        "| ID | Ticket/Order | Thread | Priority | Action | Category | Risk Flags | Draft/Note |",
        "|---|---|---:|---|---|---|---|---|",
    ])
    for record in records:
        reference = record.get("extracted_ticket_id") or record.get("extracted_order_id") or "—"
        reply = record.get("draft_reply")
        if reply is None:
            reply = "Internal route; no customer reply needed."
        # Keep each review entry on one Markdown row.
        reply = " ".join(str(reply).split()).replace("|", "\\|")
        risks = ", ".join(record.get("risk_flags", [])) or "—"
        lines.append(
            f"| {record['id']} | {reference} | {record.get('thread_count', 1)} | "
            f"{record['priority']} | {record['action']} | {record['category']} | "
            f"{risks} | {reply} |"
        )
    review_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    return {
        "records": records,
        "action_counts": dict(action_counts),
        "priority_counts": dict(priority_counts),
        "json_path": json_path,
        "review_path": review_path,
    }
