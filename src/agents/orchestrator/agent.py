"""Master Orchestrator Agent: Coordinates the 9 specialized agents sequentially with telemetry."""
import json
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session

from src.agents.base.agent import BaseAgent
from src.agents.document_intake import DocumentIntakeAgent
from src.agents.contract_parsing import ContractParsingAgent
from src.agents.security_audit import SecurityAuditAgent
from src.agents.clause_extraction import ClauseExtractionAgent
from src.agents.compliance import ComplianceAgent
from src.agents.historical_comparison import HistoricalComparisonAgent
from src.agents.risk_assessment import RiskAssessmentAgent
from src.agents.negotiation import NegotiationAgent
from src.agents.executive_summary import ExecutiveSummaryAgent
from src.database.repositories import (
    ContractRepository,
    ClauseRepository,
    RiskRepository,
    AuditRepository,
)
from src.config.logging_config import logger


class OrchestratorAgent(BaseAgent):
    """Sequential master coordinator managing data flow across the 9 review agents."""

    def __init__(self):
        super().__init__(
            name="OrchestratorAgent",
            role="Autonomous Multi-Agent Workflow Coordinator",
        )
        # Instantiate 9 specialized agents in sequence
        self.agent_pipeline = [
            DocumentIntakeAgent(),
            ContractParsingAgent(),
            SecurityAuditAgent(),
            ClauseExtractionAgent(),
            ComplianceAgent(),
            HistoricalComparisonAgent(),
            RiskAssessmentAgent(),
            NegotiationAgent(),
            ExecutiveSummaryAgent(),
        ]

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the 9 specialized agents sequentially."""
        pipeline_context = context.copy()
        telemetry_records: List[Dict[str, Any]] = []

        logger.info("Starting Orchestrator 9-agent sequence for contract.")

        for agent in self.agent_pipeline:
            # Execute individual agent
            agent_output = agent.run(pipeline_context)
            # Update cumulative context for downstream agents
            pipeline_context.update(agent_output)
            # Collect isolated telemetry
            telemetry_records.append(agent.get_telemetry())

        return {
            "telemetry": telemetry_records,
            "pipeline_context": pipeline_context,
        }

    def execute_and_persist(
        self,
        contract_id: int,
        file_path: str,
        db: Optional[Session] = None,
    ) -> Dict[str, Any]:
        """Run full orchestrator pipeline and record all outputs into the database."""
        initial_context = {
            "contract_id": contract_id,
            "file_path": file_path,
        }

        # Run pipeline
        orchestrator_output = self.run(initial_context)
        telemetry = orchestrator_output["telemetry"]
        ctx = orchestrator_output["pipeline_context"]

        clauses_data = ctx.get("clauses", [])
        risks_data = ctx.get("risks", [])
        redlines_data = ctx.get("redlines", [])
        exec_summary = ctx.get("executive_summary_markdown", "")
        overall_score = ctx.get("overall_score", 0.0)
        overall_score_100 = ctx.get("overall_score_100", 0)
        severity = ctx.get("overall_severity", "low")
        pii_counts = ctx.get("counts", {})
        checksum = ctx.get("sha256_checksum", "")

        # Persist to DB if session provided
        if db:
            contract_repo = ContractRepository(db)
            clause_repo = ClauseRepository(db)
            risk_repo = RiskRepository(db)
            audit_repo = AuditRepository(db)

            # 1. Clear old clauses & risks for re-run
            clause_repo.delete_by_contract(contract_id)
            risk_repo.delete_by_contract(contract_id)

            # 2. Persist Clauses
            created_clauses = []
            for c in clauses_data:
                created_c = clause_repo.create(
                    contract_id=contract_id,
                    type_tag=c.get("type_tag", "other"),
                    text=c.get("text", ""),
                    compliance_status=c.get("compliance_status", "compliant"),
                    compliance_notes=c.get("compliance_notes"),
                )
                created_clauses.append(created_c)

            # 3. Persist Risks linked to Clauses where appropriate
            for idx, r in enumerate(risks_data):
                linked_clause_id = created_clauses[idx].id if idx < len(created_clauses) else None
                risk_repo.create(
                    contract_id=contract_id,
                    clause_id=linked_clause_id,
                    risk_score=r.get("risk_score", 0.0),
                    severity=r.get("severity", "low"),
                    description=r.get("description", ""),
                    recommendation=r.get("recommendation"),
                )

            # 4. Package metadata JSON
            metadata_dict = {
                "sha256": checksum,
                "overall_risk_score": overall_score,
                "risk_score_100": overall_score_100,
                "severity": severity,
                "flagged_clauses": ctx.get("flagged_clauses_count", 0),
                "high_risk_count": ctx.get("high_risk_count", 0),
                "critical_risk_count": ctx.get("critical_risk_count", 0),
                "pii_summary": pii_counts,
                "executive_summary": exec_summary,
                "redlines": redlines_data,
                "telemetry": telemetry,
                "extracted_entities": ctx.get("extracted_entities", {}),
            }

            contract_repo.update_metadata(contract_id, json.dumps(metadata_dict))
            contract_repo.update_status(contract_id, "completed")

            # 5. Audit Log
            audit_repo.log(
                action="ANALYSIS_COMPLETED",
                details=f"9-Agent pipeline completed. Risk: {overall_score_100}/100 [{severity.upper()}].",
                contract_id=contract_id,
            )

        return {
            "contract_id": contract_id,
            "status": "completed",
            "overall_score": overall_score,
            "overall_score_100": overall_score_100,
            "severity": severity,
            "executive_summary": exec_summary,
            "clauses": clauses_data,
            "risks": risks_data,
            "redlines": redlines_data,
            "telemetry": telemetry,
            "pii_summary": pii_counts,
        }
