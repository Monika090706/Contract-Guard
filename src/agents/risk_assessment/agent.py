"""Risk Assessment Agent: Calculates clause-level and aggregate risk scores and severity."""
from typing import Any, Dict, List
from src.agents.base.agent import BaseAgent
from src.tools.risk_calculator import RiskCalculator


class RiskAssessmentAgent(BaseAgent):
    """Performs actuarial legal risk assessment, computing scores and assigning severities."""

    def __init__(self):
        super().__init__(
            name="RiskAssessmentAgent",
            role="Quantitative Risk Assessor & Scorer",
        )

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        clauses = context.get("clauses", [])
        if not clauses:
            raise ValueError("No clauses found in pipeline context for risk assessment")

        evaluated_clauses: List[Dict[str, Any]] = []
        risks_list: List[Dict[str, Any]] = []

        for clause in clauses:
            c_type = clause.get("type_tag", "other")
            compliance_status = clause.get("compliance_status", "compliant")
            precedent_similarity = clause.get("precedent_similarity", 0.5)

            # Compute normalized score 0.0 - 1.0
            score = RiskCalculator.calculate_clause_risk(
                clause_type=c_type,
                compliance_status=compliance_status,
                precedent_similarity=precedent_similarity,
            )
            severity = RiskCalculator.get_severity_level(score)

            description = f"Risk in {c_type.replace('_', ' ').title()}: {clause.get('compliance_notes', 'Standard risk.')}"
            if severity in ("high", "critical"):
                recommendation = f"Urgent: Counter-propose redline to align {c_type} with standard bilateral terms."
            elif severity == "medium":
                recommendation = f"Advisory: Seek minor clarification or mutual revision on {c_type}."
            else:
                recommendation = "Acceptable: Clause poses negligible enterprise exposure."

            risk_item = {
                "clause_index": clause.get("index"),
                "clause_type": c_type,
                "risk_score": score,
                "severity": severity,
                "description": description,
                "recommendation": recommendation,
            }
            risks_list.append(risk_item)

            evaluated_clauses.append({
                **clause,
                "risk_score": score,
                "severity": severity,
                "risk_description": description,
                "risk_recommendation": recommendation,
            })

        # Calculate overall contract risk profile
        contract_risk_profile = RiskCalculator.calculate_contract_risk(evaluated_clauses)

        return {
            "overall_score": contract_risk_profile["overall_score"],
            "overall_score_100": contract_risk_profile["overall_score_100"],
            "overall_severity": contract_risk_profile["severity"],
            "high_risk_count": contract_risk_profile["high_risk_count"],
            "critical_risk_count": contract_risk_profile["critical_risk_count"],
            "flagged_clauses_count": contract_risk_profile["flagged_clauses"],
            "risks": risks_list,
            "clauses": evaluated_clauses,
        }
