"""Security headers middleware and global request exception handlers."""
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response, JSONResponse
from src.config.logging_config import logger


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Enforce defense-in-depth security response headers."""

    async def dispatch(self, request: Request, call_next):
        response: Response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        return response


async def global_exception_handler(request: Request, exc: Exception):
    """Fallback handler catching unhandled exceptions and returning structured JSON."""
    logger.error("Unhandled error processing %s %s: %s", request.method, request.url.path, exc, exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "InternalServerError",
            "message": "An unexpected error occurred processing the request.",
            "detail": str(exc),
            "path": request.url.path,
        },
    )
