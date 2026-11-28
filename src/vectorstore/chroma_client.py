"""Persistent ChromaDB client for semantic legal clause precedent matching."""
import math
import os
import re
from typing import Any, Dict, List, Optional
import chromadb
from chromadb.config import Settings as ChromaSettings
from src.config.settings import settings
from src.config.logging_config import logger

# Seed standard corporate precedent library
APPROVED_PRECEDENTS = [
    {
        "id": "prec_indemnity_mutual",
        "clause_type": "indemnity",
        "title": "Mutual Indemnification Standard",
        "text": (
            "Each party shall defend, indemnify, and hold harmless the other party and its officers, "
            "directors, and employees from and against any third-party claims, liabilities, damages, "
            "and reasonable legal expenses arising out of gross negligence, willful misconduct, or material breach of this Agreement."
        ),
        "risk_rating": "low",
        "compliance": "standard_approved",
    },
    {
        "id": "prec_liability_cap",
        "clause_type": "liability",
        "title": "Standard 12-Month Aggregate Liability Cap",
        "text": (
            "In no event shall either party's aggregate cumulative liability under this Agreement exceed "
            "the total amounts actually paid or payable by Customer to Company during the twelve (12) month "
            "period immediately preceding the incident giving rise to such liability."
        ),
        "risk_rating": "low",
        "compliance": "standard_approved",
    },
    {
        "id": "prec_governing_delaware",
        "clause_type": "governing_law",
        "title": "Delaware Governing Law & Exclusive Jurisdiction",
        "text": (
            "This Agreement and all disputes arising hereunder shall be governed by and construed in accordance "
            "with the laws of the State of Delaware, without giving effect to conflict of laws principles. The parties "
            "consent to the exclusive jurisdiction of the state and federal courts located in New Castle County, Delaware."
        ),
        "risk_rating": "low",
        "compliance": "standard_approved",
    },
    {
        "id": "prec_confidentiality_mutual",
        "clause_type": "confidentiality",
        "title": "Mutual Non-Disclosure & 3-Year Protection Term",
        "text": (
            "Recipient agrees to hold Disclosing Party's Confidential Information in strict confidence and not to disclose "
            "such information to any third party for a period of three (3) years from the date of disclosure, exercising at least "
            "the same degree of care as it uses to protect its own confidential information of like kind."
        ),
        "risk_rating": "low",
        "compliance": "standard_approved",
    },
    {
        "id": "prec_termination_cause",
        "clause_type": "termination",
        "title": "Termination for Cause with 30-Day Cure Period",
        "text": (
            "Either party may terminate this Agreement immediately upon written notice if the other party materially "
            "breaches any provision and fails to cure such material breach within thirty (30) calendar days of receipt of written notice."
        ),
        "risk_rating": "low",
        "compliance": "standard_approved",
    },
    {
        "id": "prec_ip_ownership",
        "clause_type": "intellectual_property",
        "title": "Customer Data Ownership & Vendor Platform Retention",
        "text": (
            "Customer retains all right, title, and interest in and to Customer Data. Provider retains all intellectual "
            "property rights in and to the Service, documentation, software, and underlying platform architectures."
        ),
        "risk_rating": "low",
        "compliance": "standard_approved",
    },
]


def _simple_text_similarity(s1: str, s2: str) -> float:
    """Calculate token-based Jaccard/cosine similarity for fallback."""
    words1 = set(re.findall(r"\w+", s1.lower()))
    words2 = set(re.findall(r"\w+", s2.lower()))
    if not words1 or not words2:
        return 0.0
    intersection = words1.intersection(words2)
    union = words1.union(words2)
    return len(intersection) / len(union)


class PrecedentVectorStore:
    """Manages persistent ChromaDB vector storage and semantic clause matching."""

    def __init__(self, persist_dir: Optional[str] = None):
        self.persist_dir = persist_dir or settings.chroma_persist_dir
        os.makedirs(self.persist_dir, exist_ok=True)
        self.collection_name = "legal_precedents"
        self._init_client()

    def _init_client(self):
        try:
            self.client = chromadb.PersistentClient(
                path=self.persist_dir,
                settings=ChromaSettings(anonymized_telemetry=False),
            )
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"description": "Standard corporate legal precedents library"},
            )
            # Seed precedents if collection is empty
            if self.collection.count() == 0:
                self._seed_precedents()
        except Exception as exc:
            logger.warning("ChromaDB initialization issue: %s. Using in-memory fallback.", exc)
            self.client = None
            self.collection = None

    def _seed_precedents(self):
        ids = [p["id"] for p in APPROVED_PRECEDENTS]
        documents = [p["text"] for p in APPROVED_PRECEDENTS]
        metadatas = [
            {
                "clause_type": p["clause_type"],
                "title": p["title"],
                "risk_rating": p["risk_rating"],
                "compliance": p["compliance"],
            }
            for p in APPROVED_PRECEDENTS
        ]
        self.collection.add(ids=ids, documents=documents, metadatas=metadatas)
        logger.info("Seeded %d standard precedents into ChromaDB.", len(ids))

    def add_precedent(self, precedent_id: str, text: str, metadata: Dict[str, Any]):
        """Add a new precedent clause to the vector store."""
        if self.collection:
            self.collection.add(
                ids=[precedent_id],
                documents=[text],
                metadatas=[metadata],
            )

    def find_similar_precedents(
        self, clause_text: str, n_results: int = 2
    ) -> List[Dict[str, Any]]:
        """Search for the most relevant precedents and return similarity metrics."""
        results: List[Dict[str, Any]] = []

        if self.collection:
            try:
                res = self.collection.query(
                    query_texts=[clause_text],
                    n_results=min(n_results, max(1, self.collection.count())),
                )
                if res and res.get("documents") and res["documents"][0]:
                    docs = res["documents"][0]
                    distances = res["distances"][0] if res.get("distances") else [0.5] * len(docs)
                    metadatas = res["metadatas"][0] if res.get("metadatas") else [{}] * len(docs)
                    ids = res["ids"][0] if res.get("ids") else ["unknown"] * len(docs)

                    for i in range(len(docs)):
                        # Chroma distance is often L2 or cosine distance; convert to similarity [0, 1]
                        dist = float(distances[i]) if i < len(distances) else 1.0
                        similarity = max(0.0, min(1.0, 1.0 / (1.0 + dist)))
                        results.append({
                            "precedent_id": ids[i],
                            "document": docs[i],
                            "similarity_score": round(similarity, 4),
                            "metadata": metadatas[i] if i < len(metadatas) else {},
                        })
                    return results
            except Exception as exc:
                logger.warning("Chroma query failed (%s); using heuristic precedent matching.", exc)

        # Fallback heuristic matcher
        for p in APPROVED_PRECEDENTS:
            sim = _simple_text_similarity(clause_text, p["text"])
            results.append({
                "precedent_id": p["id"],
                "document": p["text"],
                "similarity_score": round(sim, 4),
                "metadata": {
                    "clause_type": p["clause_type"],
                    "title": p["title"],
                    "risk_rating": p["risk_rating"],
                    "compliance": p["compliance"],
                },
            })

        results.sort(key=lambda x: x["similarity_score"], reverse=True)
        return results[:n_results]


# Global singleton instance
vector_store = PrecedentVectorStore()
