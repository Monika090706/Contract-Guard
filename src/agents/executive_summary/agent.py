"""Executive Summary Agent: Compiles all agent findings into a C-suite Markdown briefing."""
from datetime import datetime
from typing import Any, Dict, List
from src.agents.base.agent import BaseAgent
from src.config.settings import settings
from src.config.logging_config import logger


class ExecutiveSummaryAgent(BaseAgent):
    """Compiles multi-agent legal analytics into an executive Markdown briefing for leadership."""

    def __init__(self):
        super().__init__(
            name="ExecutiveSummaryAgent",
            role="C-Suite Legal Briefing Compiler",
        )

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        overall_score = context.get("overall_score_100", 0)
        overall_severity = context.get("overall_severity", "LOW").upper()
        high_risk_count = context.get("high_risk_count", 0)
        critical_risk_count = context.get("critical_risk_count", 0)
        clauses = context.get("clauses", [])
        redlines = context.get("redlines", [])
        entities = context.get("extracted_entities", {})
        pii = context.get("counts", {})

        # Optional Gemini execution if configured
        if settings.google_api_key and not settings.offline_heuristic_fallback:
            try:
                from google import genai
                client = genai.Client(api_key=settings.google_api_key)
                prompt = (
                    f"Generate a crisp, C-level executive summary in Markdown for a contract with "
                    f"Risk Score {overall_score}/100 ({overall_severity}), {len(clauses)} clauses, "
                    f"and {len(redlines)} recommended redlines."
                )
                res = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt,
                )
                if res and res.text:
                    return {
                        "executive_summary_markdown": res.text.strip(),
                        "generation_engine": "Google Gemini 2.5 Flash",
                    }
            except Exception as exc:
                logger.warning("Gemini executive summary call failed (%s); using offline heuristic generator.", exc)

        # Offline heuristic Markdown summary
        parties = entities.get("parties", [])
        parties_str = " & ".join(parties) if parties else "Unspecified Counterparties"
        jurisdiction = entities.get("jurisdiction", "Standard Jurisdictional Review")

        flagged_summary_lines = []
        for rl in redlines[:4]:
            flagged_summary_lines.append(
                f"- **{rl.get('clause_type', 'Clause').upper()}**: {rl.get('rationale')}"
            )
        if not flagged_summary_lines:
            flagged_summary_lines.append("- *No high-risk policy deviations detected.*")

        summary_md = f"""### Executive Briefing: Autonomous Legal Review

**Transaction Assessment:**
- **Counterparties:** {parties_str}
- **Assigned Risk Index:** **{overall_score}/100** (`{overall_severity}`)
- **Governing Jurisdiction:** {jurisdiction}
- **Critical Policy Violations:** {critical_risk_count} | **High Severity Flags:** {high_risk_count}

---

#### 1. Key Business & Legal Findings
The ContractGuard autonomous multi-agent pipeline evaluated **{len(clauses)} distinct clauses** against enterprise governance policies and historical precedent standards stored in ChromaDB.

{chr(10).join(flagged_summary_lines)}

---

#### 2. Actionable Legal Recommendations
1. **Submit Redlines to Counterparty:** Present the **{len(redlines)} proposed counter-drafts** targeting one-sided liability and non-standard venue obligations.
2. **Data Privacy Scrubbing:** Identified and redacted **{sum(pii.values())} PII identifiers** (including emails and phone records) prior to institutional storage.
3. **Execution Decision:** {'**Revision Required** before signature.' if overall_score > 40 else '**Approved for Execution** under standard commercial authorizations.'}

*Report generated automatically by ContractGuard AI on {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC.*
"""

        return {
            "executive_summary_markdown": summary_md.strip(),
            "generation_engine": "ContractGuard Autonomous Briefing Engine (Heuristic)",
            "key_takeaways_count": len(redlines) + 2,
        }
