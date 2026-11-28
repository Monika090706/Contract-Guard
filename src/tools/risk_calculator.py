"""Mathematical risk scoring calculator and severity mapper."""
from typing import Dict, List, Any
from src.config.constants import (
    RISK_THRESHOLD_LOW,
    RISK_THRESHOLD_MEDIUM,
    RISK_THRESHOLD_HIGH,
    SeverityLevel,
)

# Clause importance weights in corporate transactions
CLAUSE_WEIGHTS = {
    "indemnity": 0.25,
    "liability": 0.25,
    "governing_law": 0.15,
    "confidentiality": 0.15,
    "termination": 0.10,
    "intellectual_property": 0.10,
    "warranty": 0.10,
    "payment": 0.05,
    "term": 0.05,
    "other": 0.05,
}


class RiskCalculator:
    """Calculates granular and overall contract risk scores from 0.0 to 1.0."""

    @staticmethod
    def calculate_clause_risk(
        clause_type: str,
        compliance_status: str,
        precedent_similarity: float,
    ) -> float:
        """Calculate normalized risk score for a single clause."""
        # Baseline compliance penalty
        if compliance_status == "non_compliant":
            status_penalty = 0.85
        elif compliance_status == "partial":
            status_penalty = 0.45
        else:
            status_penalty = 0.10

        # Precedent divergence penalty: lower similarity means higher risk
        divergence_penalty = max(0.0, 1.0 - precedent_similarity)

        # Weighted combination
        raw_score = (status_penalty * 0.7) + (divergence_penalty * 0.3)
        return round(min(1.0, max(0.0, raw_score)), 3)

    @classmethod
    def get_severity_level(cls, score: float) -> str:
        """Map numerical score (0.0 - 1.0) to standard severity enum."""
        if score < RISK_THRESHOLD_LOW:
            return SeverityLevel.LOW.value
        elif score < RISK_THRESHOLD_MEDIUM:
            return SeverityLevel.MEDIUM.value
        elif score < RISK_THRESHOLD_HIGH:
            return SeverityLevel.HIGH.value
        else:
            return SeverityLevel.CRITICAL.value

    @classmethod
    def calculate_contract_risk(cls, clauses_eval: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Aggregate risks across all clauses to produce overall contract risk profile."""
        if not clauses_eval:
            return {
                "overall_score": 0.0,
                "overall_score_100": 0,
                "severity": SeverityLevel.LOW.value,
                "high_risk_count": 0,
                "critical_risk_count": 0,
                "flagged_clauses": 0,
            }

        weighted_sum = 0.0
        total_weight = 0.0
        high_count = 0
        critical_count = 0
        flagged_count = 0

        for item in clauses_eval:
            clause_type = item.get("type_tag", "other").lower()
            score = float(item.get("risk_score", 0.0))
            weight = CLAUSE_WEIGHTS.get(clause_type, 0.05)

            weighted_sum += score * weight
            total_weight += weight

            sev = cls.get_severity_level(score)
            if sev == SeverityLevel.HIGH.value:
                high_count += 1
            elif sev == SeverityLevel.CRITICAL.value:
                critical_count += 1

            if score >= RISK_THRESHOLD_MEDIUM:
                flagged_count += 1

        overall = weighted_sum / total_weight if total_weight > 0 else 0.0
        # Boost overall if critical clauses were violated
        if critical_count > 0:
            overall = max(overall, 0.80)
        elif high_count > 0:
            overall = max(overall, 0.55)

        overall = round(min(1.0, max(0.0, overall)), 3)

        return {
            "overall_score": overall,
            "overall_score_100": int(overall * 100),
            "severity": cls.get_severity_level(overall),
            "high_risk_count": high_count,
            "critical_risk_count": critical_count,
            "flagged_clauses": flagged_count,
        }
