"""Document Intake Agent: Validates file specifications and computes SHA-256 checksum."""
import hashlib
from pathlib import Path
from typing import Any, Dict
from src.agents.base.agent import BaseAgent
from src.config.constants import (
    ALLOWED_FILE_EXTENSIONS,
    MAX_FILE_SIZE_BYTES,
)


class DocumentIntakeAgent(BaseAgent):
    """Validates file constraints, integrity, and computes SHA-256 fingerprint."""

    def __init__(self):
        super().__init__(
            name="DocumentIntakeAgent",
            role="Document Intake Specialist",
        )

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        file_path_str = context.get("file_path")
        if not file_path_str:
            raise ValueError("file_path must be provided in context")

        file_path = Path(file_path_str)
        if not file_path.exists():
            raise FileNotFoundError(f"Target document not found: {file_path_str}")

        file_size = file_path.stat().st_size
        if file_size > MAX_FILE_SIZE_BYTES:
            raise ValueError(
                f"File size ({file_size} bytes) exceeds maximum allowable limit of {MAX_FILE_SIZE_BYTES} bytes."
            )

        suffix = file_path.suffix.lower()
        if suffix not in ALLOWED_FILE_EXTENSIONS:
            raise ValueError(
                f"File extension '{suffix}' not supported. Allowed formats: {ALLOWED_FILE_EXTENSIONS}"
            )

        # Compute SHA-256
        sha256 = hashlib.sha256()
        with open(file_path, "rb") as f:
            for block in iter(lambda: f.read(65536), b""):
                sha256.update(block)
        checksum = sha256.hexdigest()

        return {
            "file_name": file_path.name,
            "file_path": str(file_path),
            "file_size_bytes": file_size,
            "file_extension": suffix,
            "sha256_checksum": checksum,
            "is_valid": True,
            "message": "File integrity verified and accepted into ContractGuard vault.",
        }
