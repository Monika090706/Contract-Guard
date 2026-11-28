"""System health and heartbeat monitoring endpoint."""
import sys
from datetime import datetime
from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from src.config.settings import settings
from src.database.session import get_db
from src.vectorstore.chroma_client import vector_store

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("")
def health_check(db: Session = Depends(get_db)):
    """Health heartbeat endpoint checking DB, VectorStore, and system runtimes."""
    db_status = "healthy"
    try:
        db.execute(text("SELECT 1"))
    except Exception as exc:
        db_status = f"unhealthy: {str(exc)}"

    chroma_status = "healthy"
    try:
        count = vector_store.collection.count() if vector_store.collection else 0
        chroma_detail = f"active ({count} precedents indexed)"
    except Exception as exc:
        chroma_status = "unhealthy"
        chroma_detail = str(exc)

    return {
        "status": "healthy" if db_status == "healthy" else "degraded",
        "service": settings.app_name,
        "version": settings.app_version,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "python_version": sys.version.split()[0],
        "database": {
            "status": db_status,
            "engine": "PostgreSQL" if "postgresql" in settings.database_url else "SQLite",
        },
        "vector_store": {
            "status": chroma_status,
            "details": chroma_detail,
        },
        "agents": {
            "orchestrator": "ready",
            "offline_heuristic_fallback": settings.offline_heuristic_fallback,
            "google_adk_api_configured": bool(settings.google_api_key),
        },
    }
