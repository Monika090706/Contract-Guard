"""Unit tests for database models and repository CRUD operations."""
from src.database.models import User, Contract, Clause, Risk, Approval, AuditLog
from src.database.repositories import (
    UserRepository,
    ContractRepository,
    ClauseRepository,
    RiskRepository,
    ApprovalRepository,
    AuditRepository,
)


def test_user_repository_crud(db_session):
    """Test user creation, retrieval by email, and listing."""
    repo = UserRepository(db_session)
    user = repo.create(
        email="general_counsel@acme.com",
        hashed_password="hashed_secret_test",
        role="legal_counsel",
    )
    assert user.id is not None
    assert user.email == "general_counsel@acme.com"

    fetched = repo.get_by_email("general_counsel@acme.com")
    assert fetched is not None
    assert fetched.id == user.id

    all_users = repo.list_all()
    assert len(all_users) >= 1


def test_contract_repository_crud(db_session):
    """Test contract creation, status updates, metadata updates, and deletion."""
    repo = ContractRepository(db_session)
    contract = repo.create(
        title="Acme SaaS Master Agreement",
        file_path="/storage/uploads/acme_saas.pdf",
        file_type="pdf",
        status="uploaded",
    )
    assert contract.id is not None
    assert contract.status == "uploaded"

    updated = repo.update_status(contract.id, "processing")
    assert updated.status == "processing"

    meta_updated = repo.update_metadata(contract.id, '{"score": 45}')
    assert meta_updated.metadata_json == '{"score": 45}'

    fetched = repo.get_by_id(contract.id)
    assert fetched is not None

    deleted = repo.delete(contract.id)
    assert deleted is True
    assert repo.get_by_id(contract.id) is None


def test_clause_and_risk_repositories(db_session):
    """Test clause batch persistence and linked risk evaluation items."""
    c_repo = ContractRepository(db_session)
    contract = c_repo.create(
        title="Indemnity Test Agreement",
        file_path="/storage/test.txt",
        file_type="txt",
    )

    clause_repo = ClauseRepository(db_session)
    clause = clause_repo.create(
        contract_id=contract.id,
        type_tag="indemnity",
        text="Customer shall indemnify Vendor.",
        compliance_status="non_compliant",
        compliance_notes="Unilateral indemnity",
    )
    assert clause.id is not None
    assert clause.type_tag == "indemnity"

    risk_repo = RiskRepository(db_session)
    risk = risk_repo.create(
        contract_id=contract.id,
        clause_id=clause.id,
        risk_score=0.85,
        severity="critical",
        description="One-sided indemnification liability",
        recommendation="Replace with bilateral indemnification",
    )
    assert risk.id is not None
    assert risk.risk_score == 0.85
    assert risk.severity == "critical"

    clauses = clause_repo.get_by_contract(contract.id)
    assert len(clauses) == 1

    risks = risk_repo.get_by_contract(contract.id)
    assert len(risks) == 1


def test_approval_and_audit_repositories(db_session):
    """Test approval workflow recording and audit log tracking."""
    c_repo = ContractRepository(db_session)
    contract = c_repo.create(
        title="NDA Partnership Agreement",
        file_path="/storage/nda.txt",
        file_type="txt",
    )

    app_repo = ApprovalRepository(db_session)
    approval = app_repo.create(
        contract_id=contract.id,
        decision="approved",
        comments="Terms meet all standards.",
    )
    assert approval.id is not None
    assert approval.decision == "approved"

    latest = app_repo.get_latest_by_contract(contract.id)
    assert latest is not None
    assert latest.decision == "approved"

    audit_repo = AuditRepository(db_session)
    log = audit_repo.log(
        action="CONTRACT_UPLOADED",
        details="Document uploaded to vault",
        contract_id=contract.id,
    )
    assert log.id is not None
    assert log.action == "CONTRACT_UPLOADED"

    logs = audit_repo.get_by_contract(contract.id)
    assert len(logs) == 1
