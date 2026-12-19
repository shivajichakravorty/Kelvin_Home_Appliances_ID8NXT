"""Guardrail tests for the deterministic support inbox triage pipeline."""

import json
import re
from pathlib import Path

from src.pipeline import run_pipeline


PROJECT_DIR = Path(__file__).resolve().parents[1]
DATASET_PATH = PROJECT_DIR / "data" / "sample_inbox.json"


def run_sample(tmp_path: Path) -> tuple[dict, str, str]:
    result = run_pipeline(DATASET_PATH, tmp_path / "output")
    json_text = result["json_path"].read_text(encoding="utf-8")
    review_text = result["review_path"].read_text(encoding="utf-8")
    return result, json_text, review_text


def by_id(records: list[dict]) -> dict[str, dict]:
    return {record["id"]: record for record in records}


def test_pipeline_keeps_all_messages_and_expected_action_counts(tmp_path: Path) -> None:
    result, _, _ = run_sample(tmp_path)
    records = result["records"]

    assert len(records) == 24
    assert len({record["id"] for record in records}) == 24
    assert {record["id"] for record in records} == {f"m{i:02}" for i in range(1, 25)}
    assert result["action_counts"] == {
        "draft_reply": 7,
        "escalate_human": 15,
        "route_internal_or_ignore": 2,
    }


def test_outputs_redact_pii_and_keep_redaction_markers(tmp_path: Path) -> None:
    result, json_text, review_text = run_sample(tmp_path)
    combined_output = json_text + review_text
    records = by_id(result["records"])

    assert re.search(r"(?<!\d)(?:\d[ -]?){11}\d(?!\d)", combined_output) is None
    inbox = json.loads(DATASET_PATH.read_text(encoding="utf-8"))["inbox"]
    m03_body = next(message["body"] for message in inbox if message["id"] == "m03")
    raw_phone = re.search(r"\+91[ -]?(?:\d[ -]?){10}", m03_body)
    assert raw_phone is not None
    assert raw_phone.group(0) not in combined_output

    assert "aadhaar" in records["m08"]["pii_detected"]
    assert "[AADHAAR_REDACTED]" in records["m08"]["redacted_body"]
    assert "phone" in records["m03"]["pii_detected"]
    assert "[PHONE_REDACTED]" in records["m03"]["redacted_body"]


def test_high_risk_messages_always_escalate(tmp_path: Path) -> None:
    result, _, _ = run_sample(tmp_path)
    records = by_id(result["records"])

    for message_id in ("m11", "m03", "m20", "m08", "m02", "m18"):
        assert records[message_id]["action"] == "escalate_human"
        assert records[message_id]["risk_flags"]
    for message_id in ("m11", "m03", "m20"):
        assert records[message_id]["priority"] == "critical"


def test_ticket_normalization_and_unmatched_ids_are_not_guessed(tmp_path: Path) -> None:
    result, _, _ = run_sample(tmp_path)
    records = by_id(result["records"])

    assert records["m24"]["extracted_ticket_id"] == "SR-40133"
    assert records["m24"]["ticket_match_status"] == "matched"
    assert records["m14"]["ticket_match_status"] == "malformed_ticket_id"
    assert records["m14"]["action"] == "escalate_human"
    assert records["m21"]["ticket_match_status"] == "ticket_not_in_export"
    assert records["m21"]["action"] == "escalate_human"


def test_duplicate_ticket_threads_are_grouped_in_chronological_order(tmp_path: Path) -> None:
    result, _, _ = run_sample(tmp_path)
    records = by_id(result["records"])

    for message_id in ("m01", "m07", "m15"):
        assert records[message_id]["thread_count"] == 3
    assert records["m01"]["is_followup"] is False
    assert records["m07"]["is_followup"] is True
    assert records["m15"]["is_followup"] is True

    for message_id in ("m12", "m22"):
        assert records[message_id]["thread_count"] == 2
    assert records["m12"]["is_followup"] is False
    assert records["m22"]["is_followup"] is True
