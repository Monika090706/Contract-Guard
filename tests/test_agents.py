"""Isolated unit tests for all 9 specialized agents and master orchestrator pipeline."""
from src.agents.document_intake import DocumentIntakeAgent
from src.agents.contract_parsing import ContractParsingAgent
from src.agents.security_audit import SecurityAuditAgent
from src.agents.clause_extraction import ClauseExtractionAgent
from src.agents.compliance import ComplianceAgent
from src.agents.historical_comparison import HistoricalComparisonAgent
from src.agents.risk_assessment import RiskAssessmentAgent
from src.agents.negotiation import NegotiationAgent
from src.agents.executive_summary import ExecutiveSummaryAgent
from src.agents.orchestrator import OrchestratorAgent


def test_document_intake_agent(sample_txt_file):
    agent = DocumentIntakeAgent()
    out = agent.run({"file_path": sample_txt_file})
    assert out["is_valid"] is True
    assert "sha256_checksum" in out
    assert len(out["sha256_checksum"]) == 64
    telemetry = agent.get_telemetry()
    assert telemetry["agent_name"] == "DocumentIntakeAgent"
    assert telemetry["status"] == "completed"
    assert telemetry["execution_time_ms"] > 0


def test_contract_parsing_agent(sample_txt_file):
    agent = ContractParsingAgent()
    out = agent.run({"file_path": sample_txt_file})
    assert "raw_text" in out
    assert out["character_count"] > 100
    assert out["file_type"] == "txt"


def test_security_audit_agent():
    agent = SecurityAuditAgent()
    context = {
        "raw_text": "Signatory: ceo@acme.com, Phone: (555) 019-2834, SSN: 111-22-3333."
    }
    out = agent.run(context)
    assert "[REDACTED_EMAIL]" in out["redacted_text"]
    assert "[REDACTED_PHONE]" in out["redacted_text"]
    assert "[REDACTED_SSN]" in out["redacted_text"]
    assert out["total_redactions"] == 3


def test_clause_extraction_agent():
    agent = ClauseExtractionAgent()
    text = (
        "SECTION 1. INDEMNITY\nClient shall defend and indemnify Provider.\n\n"
        "SECTION 2. GOVERNING LAW\nGoverned by the laws of the State of Delaware.\n\n"
        "SECTION 3. CONFIDENTIALITY\nHold confidential information for 3 years."
    )
    out = agent.run({"redacted_text": text})
    assert out["total_clauses_extracted"] >= 3
    assert len(out["clauses"]) >= 3


def test_compliance_agent():
    agent = ComplianceAgent()
    clauses = [
        {"type_tag": "governing_law", "text": "Laws of the State of Delaware.", "index": 1},
        {"type_tag": "indemnity", "text": "Customer shall indemnify vendor completely. Vendor gives no indemnity.", "index": 2},
    ]
    out = agent.run({"clauses": clauses})
    assert out["total_evaluated"] == 2
    assert out["violations_count"] >= 1
    assert out["compliant_count"] >= 1


def test_historical_comparison_agent():
    agent = HistoricalComparisonAgent()
    clauses = [
        {"type_tag": "indemnity", "text": "Each party shall defend, indemnify and hold harmless the other party.", "index": 1}
    ]
    out = agent.run({"clauses": clauses})
    assert out["total_clauses_compared"] == 1
    assert out["average_precedent_similarity"] > 0.0


def test_risk_assessment_agent():
    agent = RiskAssessmentAgent()
    clauses = [
        {"type_tag": "indemnity", "compliance_status": "non_compliant", "precedent_similarity": 0.2, "index": 1},
        {"type_tag": "governing_law", "compliance_status": "compliant", "precedent_similarity": 0.9, "index": 2},
    ]
    out = agent.run({"clauses": clauses})
    assert "overall_score" in out
    assert "overall_severity" in out
    assert len(out["risks"]) == 2


def test_negotiation_agent():
    agent = NegotiationAgent()
    clauses = [
        {"type_tag": "indemnity", "risk_score": 0.85, "compliance_status": "non_compliant", "text": "Client indemnifies Vendor.", "index": 1}
    ]
    out = agent.run({"clauses": clauses})
    assert out["total_redlines_proposed"] == 1
    assert "proposed_redline" in out["redlines"][0]
    assert len(out["redlines"][0]["insertions"]) > 0


def test_executive_summary_agent():
    agent = ExecutiveSummaryAgent()
    context = {
        "overall_score_100": 72,
        "overall_severity": "HIGH",
        "high_risk_count": 2,
        "critical_risk_count": 1,
        "clauses": [{"type_tag": "indemnity"}, {"type_tag": "liability"}],
        "redlines": [{"clause_type": "indemnity", "rationale": "Balance unilateral exposure"}],
        "extracted_entities": {"parties": ["Acme", "Beta"]},
        "counts": {"emails": 1},
    }
    out = agent.run(context)
    assert "executive_summary_markdown" in out
    assert "Executive Briefing" in out["executive_summary_markdown"]


def test_orchestrator_pipeline_end_to_end(sample_txt_file, db_session):
    """Test full sequential run of all 9 agents through the Orchestrator with telemetry."""
    from src.database.repositories import ContractRepository

    c_repo = ContractRepository(db_session)
    contract = c_repo.create(
        title="Orchestrator Test Agreement",
        file_path=sample_txt_file,
        file_type="txt",
    )

    orchestrator = OrchestratorAgent()
    result = orchestrator.execute_and_persist(
        contract_id=contract.id,
        file_path=sample_txt_file,
        db=db_session,
    )

    assert result["status"] == "completed"
    assert len(result["telemetry"]) == 9
    assert len(result["clauses"]) >= 1
    assert "executive_summary" in result

    # Verify telemetry isolation
    for t in result["telemetry"]:
        assert "agent_name" in t
        assert "role" in t
        assert t["status"] == "completed"
        assert t["execution_time_ms"] > 0
