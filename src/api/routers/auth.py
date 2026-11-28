"""Authentication router for user registration, login, and identity verification."""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from src.database.session import get_db
from src.database.repositories.user_repo import UserRepository
from src.security.auth import hash_password, verify_password
from src.security.jwt_handler import create_access_token
from src.api.dependencies import get_current_user
from src.database.models.user import User

router = APIRouter(prefix="/auth", tags=["Authentication"])


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    role: Optional[str] = "legal_counsel"


class LoginJsonRequest(BaseModel):
    email: EmailStr
    password: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    """Register a new user with email, password, and enterprise role."""
    repo = UserRepository(db)
    existing = repo.get_by_email(req.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email address already exists.",
        )

    hashed = hash_password(req.password)
    new_user = repo.create(
        email=req.email,
        hashed_password=hashed,
        role=req.role or "legal_counsel",
    )
    return {
        "id": new_user.id,
        "email": new_user.email,
        "role": new_user.role,
        "created_at": new_user.created_at.isoformat(),
        "message": "User registered successfully.",
    }


@router.post("/token", response_model=AuthResponse)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    """OAuth2 password login returning signed JWT bearer token."""
    repo = UserRepository(db)
    user = repo.get_by_email(form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = create_access_token(
        data={"sub": str(user.id), "email": user.email, "role": user.role}
    )
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "role": user.role,
        },
    }


@router.post("/login", response_model=AuthResponse)
def login_json(req: LoginJsonRequest, db: Session = Depends(get_db)):
    """JSON-based login endpoint for SPA frontend convenience."""
    repo = UserRepository(db)
    user = repo.get_by_email(req.email)
    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )

    token = create_access_token(
        data={"sub": str(user.id), "email": user.email, "role": user.role}
    )
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "role": user.role,
        },
    }


@router.get("/me")
def get_profile(current_user: User = Depends(get_current_user)):
    """Retrieve authenticated user identity."""
    return {
        "id": current_user.id,
        "email": current_user.email,
        "role": current_user.role,
        "is_active": current_user.is_active,
        "created_at": current_user.created_at.isoformat(),
    }
