"""Clause Extraction Agent: Splits contract text into discrete clauses and tags types."""
import re
from typing import Any, Dict, List
from src.agents.base.agent import BaseAgent
from src.skills.clause_classifier import classify_clause
from src.skills.entity_extractor import extract_entities


class ClauseExtractionAgent(BaseAgent):
    """Parses document structure, identifies boundaries, and tags legal clause semantics."""

    def __init__(self):
        super().__init__(
            name="ClauseExtractionAgent",
            role="Clause Identification & Boundary Parser",
        )

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        text = context.get("redacted_text") or context.get("raw_text", "")
        if not text:
            raise ValueError("Document text is missing for clause extraction")

        extracted_entities = extract_entities(text)

        # Split text into sections/clauses based on common contract headers or paragraph breaks
        # Pattern checks for numbered clauses (e.g. "1. Term", "Section 2. Indemnity", "ARTICLE III")
        # or double newlines.
        raw_chunks = re.split(
            r"(?:\n\s*(?:Section|Article|Clause|\d+\.|\([a-z0-9]+\))\s+[A-Z][^\n]+|\n\s*\n)",
            text,
        )

        clauses: List[Dict[str, Any]] = []
        clause_counter = 1

        for chunk in raw_chunks:
            cleaned = chunk.strip()
            # Ignore trivial headers or tiny fragments
            if len(cleaned) < 40:
                continue

            c_type, confidence = classify_clause(cleaned)
            clauses.append({
                "index": clause_counter,
                "type_tag": c_type,
                "confidence": confidence,
                "text": cleaned,
                "length": len(cleaned),
            })
            clause_counter += 1

        # If chunking did not yield multiple clauses (e.g. single long block), split by paragraphs
        if len(clauses) <= 1 and len(text) > 200:
            paragraphs = [p.strip() for p in text.split("\n\n") if len(p.strip()) > 40]
            clauses = []
            for idx, p in enumerate(paragraphs, start=1):
                c_type, confidence = classify_clause(p)
                clauses.append({
                    "index": idx,
                    "type_tag": c_type,
                    "confidence": confidence,
                    "text": p,
                    "length": len(p),
                })

        type_breakdown: Dict[str, int] = {}
        for c in clauses:
            tag = c["type_tag"]
            type_breakdown[tag] = type_breakdown.get(tag, 0) + 1

        return {
            "total_clauses_extracted": len(clauses),
            "clauses": clauses,
            "type_breakdown": type_breakdown,
            "extracted_entities": extracted_entities,
        }
