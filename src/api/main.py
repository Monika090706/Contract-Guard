"""ContractGuard AI - Autonomous Multi-Agent Legal Review Platform Entrypoint."""
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from src.config.settings import settings
from src.config.logging_config import logger
from src.api.middleware import SecurityHeadersMiddleware, global_exception_handler
from src.api.routers import (
    auth_router,
    contracts_router,
    analysis_router,
    reports_router,
    approval_router,
    health_router,
)
from src.database.session import SessionLocal
from src.database.repositories.user_repo import UserRepository
from src.security.auth import hash_password


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: seed initial demo users if not present."""
    logger.info("Starting ContractGuard AI services...")
    db = SessionLocal()
    try:
        user_repo = UserRepository(db)
        # Seed default legal counsel user if database is empty
        if not user_repo.get_by_email("counsel@contractguard.ai"):
            user_repo.create(
                email="counsel@contractguard.ai",
                hashed_password=hash_password("CounselPass2026!"),
                role="legal_counsel",
            )
            logger.info("Default legal counsel account seeded: counsel@contractguard.ai")
        if not user_repo.get_by_email("admin@contractguard.ai"):
            user_repo.create(
                email="admin@contractguard.ai",
                hashed_password=hash_password("AdminPass2026!"),
                role="admin",
            )
            logger.info("Default admin account seeded: admin@contractguard.ai")
    except Exception as exc:
        logger.warning("Lifespan startup seeding note: %s", exc)
    finally:
        db.close()

    yield
    logger.info("ContractGuard AI shutting down.")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Autonomous Multi-Agent Legal Review, Risk Intelligence & Redline Platform",
    lifespan=lifespan,
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Defense-in-depth Security Headers
app.add_middleware(SecurityHeadersMiddleware)

# Global Exception Handler
app.add_exception_handler(Exception, global_exception_handler)

# Include API v1 Routers
API_V1_PREFIX = "/api/v1"
app.include_router(health_router, prefix=API_V1_PREFIX)
app.include_router(auth_router, prefix=API_V1_PREFIX)
app.include_router(contracts_router, prefix=API_V1_PREFIX)
app.include_router(analysis_router, prefix=API_V1_PREFIX)
app.include_router(reports_router, prefix=API_V1_PREFIX)
app.include_router(approval_router, prefix=API_V1_PREFIX)

# Static Files Mount for Vanilla Web Dashboard
static_dir = Path(__file__).resolve().parent.parent / "static"
static_dir.mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory=str(static_dir), html=True), name="static")


@app.get("/", include_in_schema=False)
def root_redirect():
    """Redirect root path to interactive dark-mode glassmorphic dashboard."""
    return RedirectResponse(url="/static/index.html")
