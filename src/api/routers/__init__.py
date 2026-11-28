"""API Routers package."""
from src.api.routers.auth import router as auth_router
from src.api.routers.contracts import router as contracts_router
from src.api.routers.analysis import router as analysis_router
from src.api.routers.reports import router as reports_router
from src.api.routers.approval import router as approval_router
from src.api.routers.health import router as health_router

__all__ = [
    "auth_router",
    "contracts_router",
    "analysis_router",
    "reports_router",
    "approval_router",
    "health_router",
]
