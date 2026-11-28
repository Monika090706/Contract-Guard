"""Clause database model."""
from datetime import datetime
from typing import Optional
from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.database.base import Base


class Clause(Base):
    """Extracted clause model."""

    __tablename__ = "clauses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    contract_id: Mapped[int] = mapped_column(Integer, ForeignKey("contracts.id"), nullable=False, index=True)
    type_tag: Mapped[str] = mapped_column(String(100), default="other", nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    compliance_status: Mapped[str] = mapped_column(String(50), default="pending", nullable=False)
    compliance_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    contract = relationship("Contract", back_populates="clauses")
    risks = relationship("Risk", back_populates="clause", cascade="all, delete-orphan")
