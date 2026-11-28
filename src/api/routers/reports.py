"""Reports router delivering JSON reports and dual-format PDF/TXT downloadable exports."""
import json
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from src.database.session import get_db
from src.database.repositories.contract_repo import ContractRepository
from src.database.repositories.approval_repo import ApprovalRepository
from src.database.repositories.audit_repo import AuditRepository
from src.tools.report_generator import generate_pdf_report, generate_text_report

router = APIRouter(prefix="/reports", tags=["Reports"])


def _build_report_payload(contract, db: Session) -> dict:
    meta = {}
    if contract.metadata_json:
        try:
            meta = json.loads(contract.metadata_json)
        except Exception:
            meta = {}

    approval_repo = ApprovalRepository(db)
    audit_repo = AuditRepository(db)

    latest_approval = approval_repo.get_latest_by_contract(contract.id)
    audit_logs = audit_repo.get_by_contract(contract.id)

    clauses_data = [
        {
            "id": c.id,
            "type_tag": c.type_tag,
            "text": c.text,
            "compliance_status": c.compliance_status,
            "compliance_notes": c.compliance_notes,
            "risk_score": next((r.risk_score for r in contract.risks if r.clause_id == c.id), 0.0),
        }
        for c in contract.clauses
    ]

    return {
        "id": contract.id,
        "title": contract.title,
        "file_type": contract.file_type,
        "status": contract.status,
        "created_at": contract.created_at.isoformat(),
        "risk_score_100": meta.get("risk_score_100", 0),
        "overall_score": meta.get("overall_risk_score", 0.0),
        "severity": meta.get("severity", "low"),
        "flagged_clauses": meta.get("flagged_clauses", 0),
        "executive_summary": meta.get("executive_summary", "Review complete."),
        "redlines": meta.get("redlines", []),
        "pii_summary": meta.get("pii_summary", {}),
        "clauses": clauses_data,
        "approval_decision": latest_approval.decision if latest_approval else "pending_review",
        "approval_comments": latest_approval.comments if latest_approval else "Awaiting formal review.",
        "audit_logs": [
            {"action": log.action, "details": log.details, "created_at": log.created_at.isoformat()}
            for log in audit_logs
        ],
    }


@router.get("/{contract_id}")
def get_report(contract_id: int, db: Session = Depends(get_db)):
    """Retrieve structured JSON analysis report."""
    contract_repo = ContractRepository(db)
    contract = contract_repo.get_by_id(contract_id)
    if not contract:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Contract #{contract_id} not found",
        )
    return _build_report_payload(contract, db)


@router.get("/{contract_id}/export")
def export_report(
    contract_id: int,
    format: str = Query("pdf", pattern="^(pdf|txt)$"),
    db: Session = Depends(get_db),
):
    """Export legal analysis report in either corporate PDF or plain-text format."""
    contract_repo = ContractRepository(db)
    contract = contract_repo.get_by_id(contract_id)
    if not contract:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Contract #{contract_id} not found",
        )

    payload = _build_report_payload(contract, db)
    clean_title = "".join(c for c in contract.title if c.isalnum() or c in ("-", "_")).rstrip()

    if format == "txt":
        text_content = generate_text_report(payload)
        filename = f"ContractGuard_Report_{contract_id}_{clean_title}.txt"
        return Response(
            content=text_content,
            media_type="text/plain; charset=utf-8",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )
    else:  # pdf
        pdf_bytes = generate_pdf_report(payload)
        filename = f"ContractGuard_Report_{contract_id}_{clean_title}.pdf"
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )
