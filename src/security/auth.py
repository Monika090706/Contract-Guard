"""Authentication and cryptography utilities."""
import bcrypt
from cryptography.fernet import Fernet
from src.config.settings import settings


def hash_password(password: str) -> str:
    """Hash a plaintext password using bcrypt."""
    salt = bcrypt.gensalt(rounds=12)
    hashed = bcrypt.hashpw(password.encode("utf-8"), salt)
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plaintext password against a stored bcrypt hash."""
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            hashed_password.encode("utf-8"),
        )
    except Exception:
        return False


def get_fernet_cipher() -> Fernet:
    """Retrieve Fernet instance initialized with settings key."""
    key = settings.fernet_key.encode("utf-8")
    return Fernet(key)


def encrypt_data(data: bytes) -> bytes:
    """Encrypt raw document bytes using Fernet AES-128-CBC."""
    cipher = get_fernet_cipher()
    return cipher.encrypt(data)


def decrypt_data(encrypted_data: bytes) -> bytes:
    """Decrypt Fernet-encrypted document bytes."""
    cipher = get_fernet_cipher()
    return cipher.decrypt(encrypted_data)
