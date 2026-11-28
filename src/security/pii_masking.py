"""Regex-driven Personally Identifiable Information (PII) detection and redaction."""
import re
from typing import Dict, List, Tuple, Any

# Compiled regex patterns for sensitive identifiers
EMAIL_PATTERN = re.compile(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"
)
SSN_PATTERN = re.compile(
    r"\b\d{3}-\d{2}-\d{4}\b"
)
PHONE_PATTERN = re.compile(
    r"\b(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b"
)
CREDIT_CARD_PATTERN = re.compile(
    r"\b(?:\d{4}[-\s]?){3}\d{4}\b"
)


def redact_pii(text: str) -> Tuple[str, Dict[str, int], List[Dict[str, Any]]]:
    """Detect sensitive PII in text and replace with standard redaction tokens.

    Returns:
        redacted_text: Redacted string
        counts: Summary count of redactions by type
        redaction_events: Detailed log of redaction occurrences
    """
    if not text:
        return "", {"emails": 0, "ssns": 0, "phones": 0, "credit_cards": 0}, []

    redactions: List[Dict[str, Any]] = []
    counts = {"emails": 0, "ssns": 0, "phones": 0, "credit_cards": 0}

    # Redact Emails
    def _mask_email(match):
        val = match.group(0)
        counts["emails"] += 1
        redactions.append({
            "type": "email",
            "original_hint": f"{val[:2]}***@{val.split('@')[-1]}",
            "position": match.start(),
        })
        return "[REDACTED_EMAIL]"

    redacted = EMAIL_PATTERN.sub(_mask_email, text)

    # Redact SSNs
    def _mask_ssn(match):
        counts["ssns"] += 1
        redactions.append({
            "type": "ssn",
            "original_hint": "***-**-****",
            "position": match.start(),
        })
        return "[REDACTED_SSN]"

    redacted = SSN_PATTERN.sub(_mask_ssn, redacted)

    # Redact Credit Cards
    def _mask_cc(match):
        counts["credit_cards"] += 1
        redactions.append({
            "type": "credit_card",
            "original_hint": "****-****-****-****",
            "position": match.start(),
        })
        return "[REDACTED_CARD]"

    redacted = CREDIT_CARD_PATTERN.sub(_mask_cc, redacted)

    # Redact Phone numbers
    def _mask_phone(match):
        counts["phones"] += 1
        redactions.append({
            "type": "phone",
            "original_hint": "***-***-****",
            "position": match.start(),
        })
        return "[REDACTED_PHONE]"

    redacted = PHONE_PATTERN.sub(_mask_phone, redacted)

    return redacted, counts, redactions
