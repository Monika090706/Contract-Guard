"""Approval decision workflow router for legal counsel review and sign-off."""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from src.database.session import get_db
from src.database.repositories.contract_repo import ContractRepository
from src.database.repositories.approval_repo import ApprovalRepository
from src.database.repositories.audit_repo import AuditRepository
from src.api.dependencies import get_current_user_optional
from src.database.models.user import User

router = APIRouter(prefix="/approvals", tags=["Approvals"])


class ApprovalRequest(BaseModel):
    decision: str  # approved, rejected, revision_required
    comments: Optional[str] = None


@router.post("/{contract_id}", status_code=status.HTTP_201_CREATED)
def submit_approval_decision(
    contract_id: int,
    req: ApprovalRequest,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    """Submit a formal legal counsel decision on a reviewed contract."""
    contract_repo = ContractRepository(db)
    approval_repo = ApprovalRepository(db)
    audit_repo = AuditRepository(db)

    contract = contract_repo.get_by_id(contract_id)
    if not contract:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Contract #{contract_id} not found",
        )

    valid_decisions = {"approved", "rejected", "revision_required"}
    decision_clean = req.decision.lower().strip()
    if decision_clean not in valid_decisions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid decision '{req.decision}'. Allowed choices: {valid_decisions}",
        )

    approval = approval_repo.create(
        contract_id=contract_id,
        reviewer_id=current_user.id if current_user else None,
        decision=decision_clean,
        comments=req.comments,
    )

    audit_repo.log(
        action=f"DECISION_{decision_clean.upper()}",
        details=f"Legal Counsel recorded: {decision_clean.upper()}. Notes: {req.comments or 'None'}",
        contract_id=contract_id,
    )

    return {
        "id": approval.id,
        "contract_id": contract_id,
        "decision": approval.decision,
        "comments": approval.comments,
        "reviewer_id": approval.reviewer_id,
        "created_at": approval.created_at.isoformat(),
        "message": f"Contract decision '{decision_clean}' recorded successfully.",
    }


@router.get("/{contract_id}")
def get_contract_approvals(contract_id: int, db: Session = Depends(get_db)):
    """Retrieve full audit log of approval decisions for a contract."""
    approval_repo = ApprovalRepository(db)
    approvals = approval_repo.get_by_contract(contract_id)
    return {
        "contract_id": contract_id,
        "total_records": len(approvals),
        "approvals": [
            {
                "id": a.id,
                "decision": a.decision,
                "comments": a.comments,
                "reviewer_id": a.reviewer_id,
                "created_at": a.created_at.isoformat(),
            }
            for a in approvals
        ],
    }
