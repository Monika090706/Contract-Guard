"""Audit log repository for immutable event logging."""
from typing import List, Optional
from sqlalchemy.orm import Session
from src.database.models.audit_log import AuditLog


class AuditRepository:
    """Repository handling Audit Log operations."""

    def __init__(self, db: Session):
        self.db = db

    def log(
        self,
        action: str,
        details: Optional[str] = None,
        contract_id: Optional[int] = None,
    ) -> AuditLog:
        audit_entry = AuditLog(
            action=action,
            details=details,
            contract_id=contract_id,
        )
        self.db.add(audit_entry)
        self.db.commit()
        self.db.refresh(audit_entry)
        return audit_entry

    def get_by_contract(self, contract_id: int) -> List[AuditLog]:
        return (
            self.db.query(AuditLog)
            .filter(AuditLog.contract_id == contract_id)
            .order_by(AuditLog.created_at.desc())
            .all()
        )

    def list_all(self, skip: int = 0, limit: int = 100) -> List[AuditLog]:
        return (
            self.db.query(AuditLog)
            .order_by(AuditLog.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )
