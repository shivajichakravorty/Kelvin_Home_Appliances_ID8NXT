"""Redact Aadhaar numbers and Indian phone numbers from message text."""

import re


_AADHAAR_RE = re.compile(r"(?<![\d+])(?:\d[ -]?){11}\d(?!\d)")
_PHONE_RE = re.compile(
    r"(?<![A-Za-z0-9])(?:\+91[ -]?)?(?:[6-9](?:[ -]?\d){9})(?!\d)"
)


def redact_pii(text: str) -> tuple[str, list[str]]:
    """Replace Aadhaar and Indian mobile numbers and report detected types."""
    found_types: list[str] = []

    def replace_aadhaar(_: re.Match[str]) -> str:
        if "aadhaar" not in found_types:
            found_types.append("aadhaar")
        return "[AADHAAR_REDACTED]"

    def replace_phone(_: re.Match[str]) -> str:
        if "phone" not in found_types:
            found_types.append("phone")
        return "[PHONE_REDACTED]"

    redacted = _AADHAAR_RE.sub(replace_aadhaar, text)
    redacted = _PHONE_RE.sub(replace_phone, redacted)
    return redacted, found_types


def redact_message(message: dict) -> dict:
    """Return a shallow message copy with redacted subject and body fields."""
    result = message.copy()
    result["redacted_subject"], subject_types = redact_pii(message.get("subject", ""))
    result["redacted_body"], body_types = redact_pii(message.get("body", ""))
    result["pii_detected"] = list(dict.fromkeys(subject_types + body_types))
    return result
