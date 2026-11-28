"""Contract repository for database operations."""
from typing import List, Optional
from sqlalchemy.orm import Session
from src.database.models.contract import Contract


class ContractRepository:
    """Repository handling Contract CRUD operations."""

    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        title: str,
        file_path: str,
        file_type: str,
        owner_id: Optional[int] = None,
        status: str = "uploaded",
        metadata_json: Optional[str] = None,
    ) -> Contract:
        contract = Contract(
            title=title,
            file_path=file_path,
            file_type=file_type,
            owner_id=owner_id,
            status=status,
            metadata_json=metadata_json,
        )
        self.db.add(contract)
        self.db.commit()
        self.db.refresh(contract)
        return contract

    def get_by_id(self, contract_id: int) -> Optional[Contract]:
        return self.db.query(Contract).filter(Contract.id == contract_id).first()

    def list_all(self, skip: int = 0, limit: int = 100) -> List[Contract]:
        return (
            self.db.query(Contract)
            .order_by(Contract.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def update_status(self, contract_id: int, status: str) -> Optional[Contract]:
        contract = self.get_by_id(contract_id)
        if contract:
            contract.status = status
            self.db.commit()
            self.db.refresh(contract)
        return contract

    def update_metadata(self, contract_id: int, metadata_json: str) -> Optional[Contract]:
        contract = self.get_by_id(contract_id)
        if contract:
            contract.metadata_json = metadata_json
            self.db.commit()
            self.db.refresh(contract)
        return contract

    def delete(self, contract_id: int) -> bool:
        contract = self.get_by_id(contract_id)
        if contract:
            self.db.delete(contract)
            self.db.commit()
            return True
        return False
