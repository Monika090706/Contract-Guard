"""Historical Comparison Agent: Matches clauses against approved precedent standards in ChromaDB."""
from typing import Any, Dict, List
from src.agents.base.agent import BaseAgent
from src.vectorstore.chroma_client import vector_store


class HistoricalComparisonAgent(BaseAgent):
    """Compares extracted clauses against institutional precedents using semantic vector embeddings."""

    def __init__(self):
        super().__init__(
            name="HistoricalComparisonAgent",
            role="Legal Precedent & Knowledge Base Matcher",
        )

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        clauses = context.get("clauses", [])
        if not clauses:
            raise ValueError("No clauses available for historical comparison")

        augmented_clauses: List[Dict[str, Any]] = []
        similarity_scores: List[float] = []

        for clause in clauses:
            text = clause.get("text", "")
            matches = vector_store.find_similar_precedents(text, n_results=1)

            if matches:
                top_match = matches[0]
                similarity = top_match.get("similarity_score", 0.5)
                precedent_info = {
                    "matched_id": top_match.get("precedent_id"),
                    "title": top_match.get("metadata", {}).get("title", "Standard Precedent"),
                    "similarity_score": similarity,
                    "precedent_text": top_match.get("document", ""),
                }
            else:
                similarity = 0.5
                precedent_info = {
                    "matched_id": None,
                    "title": "No match found",
                    "similarity_score": 0.5,
                    "precedent_text": "",
                }

            similarity_scores.append(similarity)
            augmented_clauses.append({
                **clause,
                "precedent_similarity": similarity,
                "closest_precedent": precedent_info,
            })

        avg_similarity = (
            round(sum(similarity_scores) / len(similarity_scores), 3)
            if similarity_scores
            else 0.0
        )

        return {
            "total_clauses_compared": len(augmented_clauses),
            "average_precedent_similarity": avg_similarity,
            "vector_store_collection": vector_store.collection_name,
            "clauses": augmented_clauses,
        }
