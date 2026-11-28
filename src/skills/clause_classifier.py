"""Modular clause classification skill using semantic pattern matching and legal keywords."""
import re
from typing import Dict, Tuple
from src.config.constants import ClauseType

# Keywords and patterns for legal classification
CLASSIFICATION_RULES = {
    ClauseType.INDEMNITY: [
        r"\bindemnif(?:y|ies|ication|ied)\b",
        r"\bhold harmless\b",
        r"\bdefend and hold harmless\b",
        r"\bindemnity obligations?\b",
    ],
    ClauseType.LIABILITY: [
        r"\blimitation of liability\b",
        r"\bliability cap\b",
        r"\bconsequential damages\b",
        r"\bpunitive damages\b",
        r"\bin no event shall (?:either|neither) party be liable\b",
        r"\baggregate cumulative liability\b",
    ],
    ClauseType.GOVERNING_LAW: [
        r"\bgoverning law\b",
        r"\blaws of the state of\b",
        r"\bjurisdiction and venue\b",
        r"\bexclusive jurisdiction\b",
        r"\bconstrued in accordance with the laws\b",
    ],
    ClauseType.CONFIDENTIALITY: [
        r"\bconfidential information\b",
        r"\bnon-disclosure\b",
        r"\bproprietary information\b",
        r"\bhold in strict confidence\b",
        r"\btrade secrets\b",
    ],
    ClauseType.TERMINATION: [
        r"\btermination for cause\b",
        r"\btermination for convenience\b",
        r"\bterminate this agreement\b",
        r"\bthirty \(30\) (?:calendar )?days written notice\b",
        r"\bcure period\b",
    ],
    ClauseType.INTELLECTUAL_PROPERTY: [
        r"\bintellectual property\b",
        r"\bpatent|copyright|trademark\b",
        r"\bownership of work product\b",
        r"\bcustomer data ownership\b",
        r"\bproprietary rights\b",
    ],
    ClauseType.WARRANTY: [
        r"\bwarranties and representations\b",
        r"\bas is, where is\b",
        r"\bdisclaimer of warranties\b",
        r"\bmerchantability\b",
        r"\bfitness for a particular purpose\b",
    ],
    ClauseType.PAYMENT: [
        r"\bpayment terms\b",
        r"\binvoices?\b",
        r"\bnet \d+ days\b",
        r"\blate payment fee\b",
        r"\btaxes and withholdings\b",
    ],
    ClauseType.TERM: [
        r"\binitial term\b",
        r"\brenewal term\b",
        r"\beffective date\b",
        r"\bterm of this agreement\b",
    ],
}


def classify_clause(text: str) -> Tuple[str, float]:
    """Classify legal clause text into standardized ClauseType.

    Returns:
        (clause_type, confidence_score)
    """
    lower_text = text.lower()
    scores: Dict[str, int] = {}

    for c_type, patterns in CLASSIFICATION_RULES.items():
        match_count = 0
        for pat in patterns:
            if re.search(pat, lower_text):
                match_count += 1
        if match_count > 0:
            scores[c_type.value] = match_count

    if not scores:
        return ClauseType.OTHER.value, 0.40

    # Pick highest scoring type
    best_type = max(scores, key=scores.get)
    max_matches = scores[best_type]
    confidence = min(0.98, 0.55 + (max_matches * 0.15))
    return best_type, round(confidence, 2)
