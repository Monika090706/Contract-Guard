"""Clause repository for database operations."""
from typing import List, Optional
from sqlalchemy.orm import Session
from src.database.models.clause import Clause


class ClauseRepository:
    """Repository handling Clause CRUD operations."""

    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        contract_id: int,
        type_tag: str,
        text: str,
        compliance_status: str = "pending",
        compliance_notes: Optional[str] = None,
    ) -> Clause:
        clause = Clause(
            contract_id=contract_id,
            type_tag=type_tag,
            text=text,
            compliance_status=compliance_status,
            compliance_notes=compliance_notes,
        )
        self.db.add(clause)
        self.db.commit()
        self.db.refresh(clause)
        return clause

    def create_many(self, clauses_data: List[dict]) -> List[Clause]:
        created = []
        for item in clauses_data:
            clause = Clause(
                contract_id=item["contract_id"],
                type_tag=item.get("type_tag", "other"),
                text=item["text"],
                compliance_status=item.get("compliance_status", "pending"),
                compliance_notes=item.get("compliance_notes"),
            )
            self.db.add(clause)
            created.append(clause)
        self.db.commit()
        for clause in created:
            self.db.refresh(clause)
        return created

    def get_by_contract(self, contract_id: int) -> List[Clause]:
        return self.db.query(Clause).filter(Clause.contract_id == contract_id).all()

    def delete_by_contract(self, contract_id: int) -> int:
        deleted = self.db.query(Clause).filter(Clause.contract_id == contract_id).delete()
        self.db.commit()
        return deleted
