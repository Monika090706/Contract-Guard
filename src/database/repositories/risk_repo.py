"""Risk repository for database operations."""
from typing import List, Optional
from sqlalchemy.orm import Session
from src.database.models.risk import Risk


class RiskRepository:
    """Repository handling Risk assessment CRUD operations."""

    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        contract_id: int,
        risk_score: float,
        severity: str,
        description: str,
        clause_id: Optional[int] = None,
        recommendation: Optional[str] = None,
    ) -> Risk:
        risk = Risk(
            contract_id=contract_id,
            clause_id=clause_id,
            risk_score=risk_score,
            severity=severity,
            description=description,
            recommendation=recommendation,
        )
        self.db.add(risk)
        self.db.commit()
        self.db.refresh(risk)
        return risk

    def create_many(self, risks_data: List[dict]) -> List[Risk]:
        created = []
        for item in risks_data:
            risk = Risk(
                contract_id=item["contract_id"],
                clause_id=item.get("clause_id"),
                risk_score=item.get("risk_score", 0.0),
                severity=item.get("severity", "low"),
                description=item["description"],
                recommendation=item.get("recommendation"),
            )
            self.db.add(risk)
            created.append(risk)
        self.db.commit()
        for risk in created:
            self.db.refresh(risk)
        return created

    def get_by_contract(self, contract_id: int) -> List[Risk]:
        return self.db.query(Risk).filter(Risk.contract_id == contract_id).all()

    def delete_by_contract(self, contract_id: int) -> int:
        deleted = self.db.query(Risk).filter(Risk.contract_id == contract_id).delete()
        self.db.commit()
        return deleted
