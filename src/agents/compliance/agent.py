"""Compliance Agent: Evaluates contract clauses against corporate internal legal policies."""
import re
from typing import Any, Dict, List
from src.agents.base.agent import BaseAgent
from src.config.constants import ClauseType

# Standard Corporate Legal Policy Rules
ALLOWED_JURISDICTIONS = {"delaware", "california", "new york"}


class ComplianceAgent(BaseAgent):
    """Audits clauses against enterprise governance policies and flags deviations."""

    def __init__(self):
        super().__init__(
            name="ComplianceAgent",
            role="Regulatory & Corporate Policy Validator",
        )

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        clauses = context.get("clauses", [])
        if not clauses:
            raise ValueError("No clauses found in pipeline context for compliance audit")

        evaluated_clauses: List[Dict[str, Any]] = []
        violations_count = 0
        compliant_count = 0
        partial_count = 0

        for clause in clauses:
            c_type = clause.get("type_tag", "other")
            text = clause.get("text", "")
            lower = text.lower()

            status = "compliant"
            notes = "Meets standard corporate legal guidelines."

            if c_type == ClauseType.GOVERNING_LAW.value:
                found_jurisdiction = None
                for state in ALLOWED_JURISDICTIONS:
                    if state in lower:
                        found_jurisdiction = state
                        break
                if found_jurisdiction:
                    status = "compliant"
                    notes = f"Approved jurisdiction identified: {found_jurisdiction.title()}."
                else:
                    # Check if another state or country is mentioned
                    match_any_state = re.search(r"laws of (?:the state of )?([a-zA-Z\s]+)", lower)
                    flagged_state = match_any_state.group(1).strip() if match_any_state else "unapproved jurisdiction"
                    status = "non_compliant"
                    notes = f"Policy Violation: Contract specifies '{flagged_state}'. Corporate policy mandates Delaware, California, or New York."

            elif c_type == ClauseType.INDEMNITY.value:
                # Check for mutual vs unilateral indemnity
                is_unilateral = ("customer shall indemnify" in lower or "client shall indemnify" in lower or "licensee shall indemnify" in lower) and "mutual" not in lower and "each party" not in lower
                has_gross_negligence_carveout = "gross negligence" in lower or "willful misconduct" in lower

                if is_unilateral:
                    status = "non_compliant"
                    notes = "Policy Violation: Unilateral one-sided indemnity detected. Corporate standard requires bilateral mutual indemnification."
                elif not has_gross_negligence_carveout:
                    status = "partial"
                    notes = "Warning: Indemnification clause lacks explicit gross negligence / willful misconduct carve-outs."
                else:
                    status = "compliant"
                    notes = "Approved: Mutual indemnification with standard liability carve-outs."

            elif c_type == ClauseType.LIABILITY.value:
                has_cap = "not exceed" in lower or "aggregate liability" in lower or "capped at" in lower or "total amounts paid" in lower
                is_uncapped = "unlimited" in lower or "shall not be subject to any limitation" in lower

                if is_uncapped or not has_cap:
                    status = "non_compliant"
                    notes = "Policy Violation: Uncapped or missing aggregate liability limit. Corporate policy requires an aggregate cap equal to 12 months fees."
                else:
                    status = "compliant"
                    notes = "Approved: Standard aggregate liability cap detected."

            elif c_type == ClauseType.CONFIDENTIALITY.value:
                is_mutual = "mutual" in lower or "either party" in lower or "each party" in lower or "recipient" in lower
                has_term = re.search(r"(?:two|three|five|\d+)\s*(?:\([0-9]+\)\s*)?years?", lower)
                if not is_mutual:
                    status = "partial"
                    notes = "Warning: Confidentiality protections appear one-sided."
                elif not has_term:
                    status = "partial"
                    notes = "Warning: Non-disclosure duration is indefinite; standard is 3 years."
                else:
                    status = "compliant"
                    notes = "Approved: Mutual confidentiality obligation with finite protection term."

            elif c_type == ClauseType.TERMINATION.value:
                has_cure_period = "cure" in lower or "thirty (30) days" in lower or "30 days" in lower
                immediate_convenience = "immediate" in lower and "convenience" in lower

                if immediate_convenience:
                    status = "non_compliant"
                    notes = "Policy Violation: Immediate termination for convenience without notice poses operational continuity risk."
                elif not has_cure_period:
                    status = "partial"
                    notes = "Warning: Lacks explicit 30-day notice and cure window for material breach."
                else:
                    status = "compliant"
                    notes = "Approved: Balanced termination for cause with cure window."

            # Update counters
            if status == "non_compliant":
                violations_count += 1
            elif status == "partial":
                partial_count += 1
            else:
                compliant_count += 1

            evaluated_clauses.append({
                **clause,
                "compliance_status": status,
                "compliance_notes": notes,
            })

        return {
            "total_evaluated": len(evaluated_clauses),
            "compliant_count": compliant_count,
            "partial_count": partial_count,
            "violations_count": violations_count,
            "compliance_rate_pct": round((compliant_count / len(evaluated_clauses) * 100) if evaluated_clauses else 100.0, 1),
            "clauses": evaluated_clauses,
        }
