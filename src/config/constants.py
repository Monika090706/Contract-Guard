"""Application constants, roles, and severity thresholds."""
from enum import Enum


class UserRole(str, Enum):
    ADMIN = "admin"
    LEGAL_COUNSEL = "legal_counsel"
    COMPLIANCE_OFFICER = "compliance_officer"
    VIEWER = "viewer"


class SeverityLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ContractStatus(str, Enum):
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class ApprovalDecision(str, Enum):
    APPROVED = "approved"
    REJECTED = "rejected"
    REVISION_REQUIRED = "revision_required"


class ClauseType(str, Enum):
    TERM = "term"
    INDEMNITY = "indemnity"
    LIABILITY = "liability"
    GOVERNING_LAW = "governing_law"
    CONFIDENTIALITY = "confidentiality"
    TERMINATION = "termination"
    INTELLECTUAL_PROPERTY = "intellectual_property"
    WARRANTY = "warranty"
    PAYMENT = "payment"
    OTHER = "other"


# Risk scoring thresholds
RISK_THRESHOLD_LOW = 0.25
RISK_THRESHOLD_MEDIUM = 0.50
RISK_THRESHOLD_HIGH = 0.75
# >= 0.75 is CRITICAL

MAX_FILE_SIZE_BYTES = 25 * 1024 * 1024  # 25 MB
ALLOWED_FILE_EXTENSIONS = {".pdf", ".docx", ".txt"}
ALLOWED_MIME_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "text/plain",
    "application/octet-stream",  # Fallback for some browsers
}
