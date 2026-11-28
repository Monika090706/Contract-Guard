"""Unit tests for NLP skills: clause classification and entity extraction."""
from src.skills.clause_classifier import classify_clause
from src.skills.entity_extractor import extract_entities
from src.config.constants import ClauseType


def test_classify_indemnity_clause():
    text = (
        "Customer agrees to defend, indemnify, and hold harmless Vendor and its directors "
        "from and against any third-party claims arising out of Customer's breach."
    )
    c_type, confidence = classify_clause(text)
    assert c_type == ClauseType.INDEMNITY.value
    assert confidence >= 0.5


def test_classify_liability_clause():
    text = (
        "In no event shall either party's aggregate cumulative liability under this agreement "
        "exceed the total fees paid by Customer in the preceding 12 months. Consequential damages excluded."
    )
    c_type, confidence = classify_clause(text)
    assert c_type == ClauseType.LIABILITY.value
    assert confidence >= 0.5


def test_classify_governing_law_clause():
    text = (
        "This Agreement shall be governed by and construed in accordance with the laws of the State of Delaware, "
        "without regard to conflicts of law principles. Exclusive jurisdiction lies in Delaware."
    )
    c_type, confidence = classify_clause(text)
    assert c_type == ClauseType.GOVERNING_LAW.value
    assert confidence >= 0.5


def test_classify_confidentiality_clause():
    text = (
        "Each party agrees to hold the other party's Confidential Information and proprietary trade secrets "
        "in strict confidence for a period of three (3) years."
    )
    c_type, confidence = classify_clause(text)
    assert c_type == ClauseType.CONFIDENTIALITY.value
    assert confidence >= 0.5


def test_classify_termination_clause():
    text = (
        "Either party may terminate this agreement upon thirty (30) days written notice "
        "if the other party commits a material breach and fails to cure within the cure period."
    )
    c_type, confidence = classify_clause(text)
    assert c_type == ClauseType.TERMINATION.value
    assert confidence >= 0.5


def test_entity_extraction_comprehensive():
    contract_text = """MASTER SERVICES AGREEMENT
This Agreement is entered into effective as of October 20, 2026, by and between Nexus Tech Inc. and Zenith Global LLC.
The parties agree to the exclusive jurisdiction of the State of Delaware.
Total contract value is $250,000. Liability is capped at 12 months fees.
Notice period for breach is 30 days.
"""
    entities = extract_entities(contract_text)
    assert len(entities["parties"]) == 2
    assert "Nexus Tech Inc." in entities["parties"][0]
    assert entities["jurisdiction"] == "Delaware"
    assert entities["effective_date"] == "October 20, 2026"
    assert "$250,000" in entities["monetary_amounts"]
    assert entities["liability_cap_period"] == "12 months"
    assert entities["notice_period_days"] == 30
