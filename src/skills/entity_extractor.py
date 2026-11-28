"""Legal entity extraction skill identifying parties, dates, jurisdictions, and monetary values."""
import re
from typing import Any, Dict, List


def extract_entities(text: str) -> Dict[str, Any]:
    """Extract structured legal entities from contract text.

    Returns:
        Dictionary with extracted parties, dates, jurisdictions, monetary values, and terms.
    """
    entities: Dict[str, Any] = {
        "parties": [],
        "effective_date": None,
        "jurisdiction": None,
        "monetary_amounts": [],
        "liability_cap_period": None,
        "notice_period_days": None,
    }

    # Extract Parties (e.g. "by and between Party A and Party B", or "between X, Inc. and Y, LLC")
    party_pattern = re.compile(
        r"(?:between|among|by and between)\s+([A-Z][A-Za-z0-9\s,\.\(\)]+?)(?:\s+(?:and|&)\s+)([A-Z][A-Za-z0-9\s,\.\(\)]+?)(?:\s*[\.,\n\(]|\s+dated|\s+effective|$)",
        re.IGNORECASE,
    )
    match_parties = party_pattern.search(text)
    if match_parties:
        p1 = match_parties.group(1).strip()
        p2 = match_parties.group(2).strip().rstrip(".,")
        entities["parties"] = [p1, p2]

    # Extract Effective Date
    date_pattern = re.compile(
        r"(?:effective(?: as of)?|dated(?: as of)?)\s+([A-Z][a-z]+ \d{1,2}, \d{4}|\d{1,2}/\d{1,2}/\d{4}|\d{4}-\d{2}-\d{2})",
        re.IGNORECASE,
    )
    match_date = date_pattern.search(text)
    if match_date:
        entities["effective_date"] = match_date.group(1).strip()

    # Extract Jurisdiction / Governing Law State
    state_pattern = re.compile(
        r"(?:state of|laws of|courts of)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)",
        re.IGNORECASE,
    )
    match_state = state_pattern.search(text)
    if match_state:
        entities["jurisdiction"] = match_state.group(1).strip()

    # Extract Monetary Amounts ($...)
    money_pattern = re.compile(r"\$[\d,]+(?:\.\d{2})?(?:\s*(?:million|billion|thousand))?", re.IGNORECASE)
    entities["monetary_amounts"] = list(set(money_pattern.findall(text)))

    # Extract Liability Cap period (e.g., 12 months)
    cap_period_match = re.search(r"(\d+)\s*(?:\([0-9]+\)\s*)?months?", text, re.IGNORECASE)
    if cap_period_match:
        entities["liability_cap_period"] = f"{cap_period_match.group(1)} months"

    # Extract Notice / Cure period days (e.g. 30 days)
    notice_match = re.search(r"(\d+)\s*(?:\([0-9]+\)\s*)?(?:calendar\s*)?days?", text, re.IGNORECASE)
    if notice_match:
        entities["notice_period_days"] = int(notice_match.group(1))

    return entities
