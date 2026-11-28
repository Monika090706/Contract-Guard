"""Approval repository for database operations."""
from typing import List, Optional
from sqlalchemy.orm import Session
from src.database.models.approval import Approval


class ApprovalRepository:
    """Repository handling Legal Approval decision CRUD operations."""

    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        contract_id: int,
        decision: str,
        reviewer_id: Optional[int] = None,
        comments: Optional[str] = None,
    ) -> Approval:
        approval = Approval(
            contract_id=contract_id,
            reviewer_id=reviewer_id,
            decision=decision,
            comments=comments,
        )
        self.db.add(approval)
        self.db.commit()
        self.db.refresh(approval)
        return approval

    def get_by_contract(self, contract_id: int) -> List[Approval]:
        return (
            self.db.query(Approval)
            .filter(Approval.contract_id == contract_id)
            .order_by(Approval.created_at.desc())
            .all()
        )

    def get_latest_by_contract(self, contract_id: int) -> Optional[Approval]:
        return (
            self.db.query(Approval)
            .filter(Approval.contract_id == contract_id)
            .order_by(Approval.created_at.desc())
            .first()
        )
