"""Analysis router triggering the 9-agent orchestrator pipeline and delivering telemetry."""
import json
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.database.session import get_db
from src.database.repositories.contract_repo import ContractRepository
from src.database.repositories.audit_repo import AuditRepository
from src.agents.orchestrator import OrchestratorAgent

router = APIRouter(prefix="/analysis", tags=["Analysis"])


@router.post("/{contract_id}")
def run_contract_analysis(
    contract_id: int,
    db: Session = Depends(get_db),
):
    """Trigger the autonomous 9-agent legal review pipeline for a contract."""
    contract_repo = ContractRepository(db)
    audit_repo = AuditRepository(db)

    contract = contract_repo.get_by_id(contract_id)
    if not contract:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Contract #{contract_id} not found in vault",
        )

    # Set status to processing
    contract_repo.update_status(contract_id, "processing")
    audit_repo.log(
        action="ANALYSIS_STARTED",
        details="Autonomous 9-agent sequence initiated.",
        contract_id=contract_id,
    )

    try:
        orchestrator = OrchestratorAgent()
        result = orchestrator.execute_and_persist(
            contract_id=contract_id,
            file_path=contract.file_path,
            db=db,
        )
        return {
            "success": True,
            "contract_id": contract_id,
            "status": "completed",
            "overall_score": result["overall_score"],
            "overall_score_100": result["overall_score_100"],
            "severity": result["severity"],
            "executive_summary": result["executive_summary"],
            "telemetry": result["telemetry"],
            "clauses": result["clauses"],
            "risks": result["risks"],
            "redlines": result["redlines"],
            "pii_summary": result["pii_summary"],
            "message": "9-Agent legal analysis completed successfully.",
        }
    except Exception as exc:
        contract_repo.update_status(contract_id, "failed")
        audit_repo.log(
            action="ANALYSIS_FAILED",
            details=f"Pipeline error: {str(exc)}",
            contract_id=contract_id,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis pipeline execution failed: {str(exc)}",
        )


@router.get("/{contract_id}")
def get_analysis_results(contract_id: int, db: Session = Depends(get_db)):
    """Retrieve full cached analysis results for a contract."""
    contract_repo = ContractRepository(db)
    contract = contract_repo.get_by_id(contract_id)
    if not contract:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Contract #{contract_id} not found",
        )

    meta = {}
    if contract.metadata_json:
        try:
            meta = json.loads(contract.metadata_json)
        except Exception:
            meta = {}

    return {
        "contract_id": contract.id,
        "title": contract.title,
        "status": contract.status,
        "overall_score_100": meta.get("risk_score_100", 0),
        "severity": meta.get("severity", "low"),
        "executive_summary": meta.get("executive_summary", ""),
        "telemetry": meta.get("telemetry", []),
        "redlines": meta.get("redlines", []),
        "pii_summary": meta.get("pii_summary", {}),
        "flagged_clauses": meta.get("flagged_clauses", 0),
        "clauses": [
            {
                "id": c.id,
                "type_tag": c.type_tag,
                "text": c.text,
                "compliance_status": c.compliance_status,
                "compliance_notes": c.compliance_notes,
            }
            for c in contract.clauses
        ],
        "risks": [
            {
                "id": r.id,
                "clause_id": r.clause_id,
                "risk_score": r.risk_score,
                "severity": r.severity,
                "description": r.description,
                "recommendation": r.recommendation,
            }
            for r in contract.risks
        ],
    }


@router.get("/{contract_id}/telemetry")
def get_agent_telemetry(contract_id: int, db: Session = Depends(get_db)):
    """Retrieve isolated agent telemetry records for the multi-agent inspector."""
    contract_repo = ContractRepository(db)
    contract = contract_repo.get_by_id(contract_id)
    if not contract:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Contract #{contract_id} not found",
        )

    telemetry = []
    if contract.metadata_json:
        try:
            meta = json.loads(contract.metadata_json)
            telemetry = meta.get("telemetry", [])
        except Exception:
            telemetry = []

    return {
        "contract_id": contract.id,
        "contract_status": contract.status,
        "telemetry_count": len(telemetry),
        "telemetry": telemetry,
    }
