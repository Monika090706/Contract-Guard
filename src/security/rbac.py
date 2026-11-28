"""Role-Based Access Control (RBAC) definitions and authorization checks."""
from typing import List, Set
from fastapi import HTTPException, status
from src.config.constants import UserRole


# Role permissions mapping
ROLE_HIERARCHY = {
    UserRole.ADMIN: {
        "contracts:create",
        "contracts:read",
        "contracts:delete",
        "contracts:analyze",
        "contracts:approve",
        "reports:read",
        "reports:export",
        "users:manage",
        "audit:read",
    },
    UserRole.LEGAL_COUNSEL: {
        "contracts:create",
        "contracts:read",
        "contracts:analyze",
        "contracts:approve",
        "reports:read",
        "reports:export",
        "audit:read",
    },
    UserRole.COMPLIANCE_OFFICER: {
        "contracts:create",
        "contracts:read",
        "contracts:analyze",
        "reports:read",
        "reports:export",
        "audit:read",
    },
    UserRole.VIEWER: {
        "contracts:read",
        "reports:read",
        "reports:export",
    },
}


def has_permission(user_role: str, permission: str) -> bool:
    """Check if a given role possesses the specified permission."""
    try:
        role_enum = UserRole(user_role)
    except ValueError:
        return False
    return permission in ROLE_HIERARCHY.get(role_enum, set())


def require_role(user_role: str, allowed_roles: List[UserRole]) -> None:
    """Enforce that the user role belongs to the allowed role set."""
    try:
        current = UserRole(user_role)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Invalid or unrecognized user role: {user_role}",
        )
    if current not in allowed_roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Operation not permitted for role: {user_role}",
        )
