"""Unit tests for security, password hashing, JWT handling, encryption, and PII masking."""
from datetime import timedelta
import pytest
from fastapi import HTTPException
from src.security.auth import (
    hash_password,
    verify_password,
    encrypt_data,
    decrypt_data,
)
from src.security.jwt_handler import create_access_token, decode_access_token
from src.security.pii_masking import redact_pii
from src.security.rbac import has_permission, require_role
from src.config.constants import UserRole


def test_password_hashing_and_verification():
    """Verify bcrypt hash generation and match validation."""
    plain = "SuperSecurePassword2026!"
    hashed = hash_password(plain)
    assert hashed != plain
    assert hashed.startswith("$2b$")
    assert verify_password(plain, hashed) is True
    assert verify_password("WrongPassword!", hashed) is False


def test_jwt_lifecycle():
    """Test JWT token encoding, decoding, and payload retrieval."""
    payload = {"sub": "42", "email": "lawyer@firm.com", "role": "legal_counsel"}
    token = create_access_token(payload, expires_delta=timedelta(minutes=30))
    decoded = decode_access_token(token)

    assert decoded["sub"] == "42"
    assert decoded["email"] == "lawyer@firm.com"
    assert decoded["role"] == "legal_counsel"
    assert "exp" in decoded


def test_jwt_expired_token():
    """Test that expired JWT raises ValueError."""
    payload = {"sub": "1"}
    token = create_access_token(payload, expires_delta=timedelta(seconds=-10))
    with pytest.raises(ValueError, match="expired"):
        decode_access_token(token)


def test_document_encryption_at_rest():
    """Verify Fernet AES-128-CBC encryption and decryption of document bytes."""
    secret_contract = b"CONFIDENTIAL ACQUISITION AGREEMENT - TOP SECRET"
    encrypted = encrypt_data(secret_contract)
    assert encrypted != secret_contract
    decrypted = decrypt_data(encrypted)
    assert decrypted == secret_contract


def test_pii_masking_comprehensive():
    """Test regex redaction for email, SSN, phone, and card identifiers."""
    sample_text = (
        "Contact CEO at john.doe@enterprise.com or call (415) 555-0199. "
        "Primary SSN on file is 123-45-6789. Card: 4111-2222-3333-4444."
    )
    redacted, counts, events = redact_pii(sample_text)

    assert "[REDACTED_EMAIL]" in redacted
    assert "[REDACTED_PHONE]" in redacted
    assert "[REDACTED_SSN]" in redacted
    assert "[REDACTED_CARD]" in redacted

    assert "john.doe@enterprise.com" not in redacted
    assert "123-45-6789" not in redacted
    assert "4111-2222-3333-4444" not in redacted

    assert counts["emails"] == 1
    assert counts["phones"] == 1
    assert counts["ssns"] == 1
    assert counts["credit_cards"] == 1
    assert len(events) == 4


def test_rbac_permissions_and_roles():
    """Test role hierarchy and permission checking."""
    assert has_permission(UserRole.ADMIN.value, "contracts:delete") is True
    assert has_permission(UserRole.VIEWER.value, "contracts:delete") is False
    assert has_permission(UserRole.LEGAL_COUNSEL.value, "contracts:approve") is True
    assert has_permission(UserRole.VIEWER.value, "contracts:approve") is False

    # require_role check
    require_role("admin", [UserRole.ADMIN, UserRole.LEGAL_COUNSEL])
    with pytest.raises(HTTPException):
        require_role("viewer", [UserRole.ADMIN, UserRole.LEGAL_COUNSEL])
