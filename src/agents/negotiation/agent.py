"""Negotiation Agent: Drafts proposed counter-offer redlines for flagged high-risk clauses."""
from typing import Any, Dict, List
from src.agents.base.agent import BaseAgent
from src.config.constants import ClauseType
from src.config.settings import settings
from src.config.logging_config import logger


class NegotiationAgent(BaseAgent):
    """Generates corporate redline counter-proposals with side-by-side insertions and deletions."""

    def __init__(self):
        super().__init__(
            name="NegotiationAgent",
            role="Contract Redline & Counter-Offer Strategist",
        )

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        clauses = context.get("clauses", [])
        if not clauses:
            raise ValueError("No clauses found in pipeline context for redline drafting")

        redlines: List[Dict[str, Any]] = []

        for clause in clauses:
            score = float(clause.get("risk_score", 0.0))
            status = clause.get("compliance_status", "compliant")
            c_type = clause.get("type_tag", "other")
            text = clause.get("text", "")

            # Trigger redlines for medium/high/critical or non-compliant clauses
            if score >= 0.40 or status in ("non_compliant", "partial"):
                redline_proposal = self._generate_redline(c_type, text, clause.get("compliance_notes", ""))
                if redline_proposal:
                    redlines.append({
                        "clause_index": clause.get("index"),
                        "clause_type": c_type,
                        "risk_score": score,
                        "severity": clause.get("severity", "medium"),
                        "rationale": redline_proposal["rationale"],
                        "original": text,
                        "proposed_redline": redline_proposal["proposed_redline"],
                        "insertions": redline_proposal["insertions"],
                        "deletions": redline_proposal["deletions"],
                    })

        return {
            "total_redlines_proposed": len(redlines),
            "redlines": redlines,
            "strategy_summary": f"Drafted {len(redlines)} counter-proposals mitigating unilateral exposure to balanced bilateral terms.",
        }

    def _generate_redline(self, clause_type: str, original_text: str, notes: str) -> Dict[str, Any]:
        """Generate redline text and diff markers."""
        # Check if Google Gemini API key is configured and can be called
        if settings.google_api_key and not settings.offline_heuristic_fallback:
            try:
                from google import genai
                client = genai.Client(api_key=settings.google_api_key)
                prompt = (
                    f"You are senior legal counsel. Redline the following {clause_type} clause to protect our client "
                    f"and bring it into balance: '{original_text}'. Return proposed revision."
                )
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt,
                )
                if response and response.text:
                    revised = response.text.strip()
                    return {
                        "rationale": notes or f"AI-aligned revision for {clause_type}",
                        "proposed_redline": revised,
                        "insertions": ["Bilateral protections added"],
                        "deletions": ["Unilateral indemnities removed"],
                    }
            except Exception as exc:
                logger.warning("Gemini API call failed (%s); using offline heuristic redline fallback.", exc)

        # Robust deterministic legal redline heuristic rules
        if clause_type == ClauseType.INDEMNITY.value:
            proposed = (
                "Each party shall defend, indemnify, and hold harmless the other party, its affiliates, "
                "and their respective officers, directors, and employees from and against any third-party claims, "
                "liabilities, and reasonable legal expenses to the extent arising from the indemnifying party's "
                "gross negligence, willful misconduct, or material breach of this Agreement."
            )
            return {
                "rationale": "Convert one-sided customer indemnity into bilateral mutual indemnification with gross negligence standards.",
                "proposed_redline": proposed,
                "insertions": [
                    "Each party shall defend, indemnify, and hold harmless the other party",
                    "gross negligence, willful misconduct, or material breach",
                ],
                "deletions": [
                    "Customer shall indemnify",
                    "sole and exclusive obligation",
                ],
            }

        elif clause_type == ClauseType.LIABILITY.value:
            proposed = (
                "In no event shall either party's aggregate cumulative liability arising out of or related to this "
                "Agreement exceed the total fees actually paid or payable by Customer in the twelve (12) month "
                "period immediately preceding the claim. Neither party shall be liable for indirect, incidental, or consequential damages."
            )
            return {
                "rationale": "Enforce standard 12-month trailing aggregate liability cap and bilateral consequential damages exclusion.",
                "proposed_redline": proposed,
                "insertions": [
                    "In no event shall either party's aggregate cumulative liability exceed total fees paid in the twelve (12) months",
                    "exclusion of consequential damages",
                ],
                "deletions": [
                    "unlimited liability",
                    "uncapped indemnification liabilities",
                ],
            }

        elif clause_type == ClauseType.GOVERNING_LAW.value:
            proposed = (
                "This Agreement and all disputes hereunder shall be governed by and construed in accordance with the laws "
                "of the State of Delaware, without regard to conflict of law principles. The courts of Delaware shall have exclusive jurisdiction."
            )
            return {
                "rationale": "Replace non-standard jurisdiction with corporate pre-approved Delaware venue.",
                "proposed_redline": proposed,
                "insertions": ["laws of the State of Delaware", "courts of Delaware"],
                "deletions": ["laws of foreign/unapproved jurisdiction"],
            }

        elif clause_type == ClauseType.CONFIDENTIALITY.value:
            proposed = (
                "Each party agrees to maintain the confidentiality of the other party's Confidential Information with "
                "at least reasonable care for a period of three (3) years from disclosure, disclosing only to personnel with a strict need to know."
            )
            return {
                "rationale": "Establish mutual non-disclosure obligations with a standard 3-year survival term.",
                "proposed_redline": proposed,
                "insertions": ["Each party agrees", "period of three (3) years from disclosure"],
                "deletions": ["indefinite restriction", "one-sided disclosure"],
            }

        elif clause_type == ClauseType.TERMINATION.value:
            proposed = (
                "Either party may terminate this Agreement upon thirty (30) days prior written notice if the other party "
                "materially breaches any obligation and fails to cure such breach within the thirty-day window."
            )
            return {
                "rationale": "Add balanced 30-day notice and cure window for material breach.",
                "proposed_redline": proposed,
                "insertions": ["thirty (30) days prior written notice", "cure such breach within the thirty-day window"],
                "deletions": ["immediate termination without cause"],
            }

        # Generic revision fallback
        return {
            "rationale": notes or "Add mutual standard language to balance commercial obligations.",
            "proposed_redline": f"Subject to reasonable commercial efforts and mutual consent: {original_text}",
            "insertions": ["mutual consent and reasonable commercial efforts"],
            "deletions": [],
        }
