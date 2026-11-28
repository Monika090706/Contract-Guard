"""Contracts router handling file uploads, sample contracts, and vault listing."""
import json
import os
import shutil
from pathlib import Path
from typing import List, Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from src.config.constants import ALLOWED_FILE_EXTENSIONS, MAX_FILE_SIZE_BYTES
from src.config.settings import settings
from src.database.session import get_db
from src.database.repositories.contract_repo import ContractRepository
from src.database.repositories.audit_repo import AuditRepository
from src.database.models.user import User
from src.api.dependencies import get_current_user_optional

router = APIRouter(prefix="/contracts", tags=["Contracts"])

# Sample contracts for 1-click testing in UI
SAMPLE_CONTRACTS = {
    "msa": {
        "title": "Enterprise Cloud SaaS Master Services Agreement.txt",
        "file_type": "txt",
        "text": """MASTER SERVICES AGREEMENT

This Master Services Agreement ("Agreement") is entered into effective as of October 15, 2026, by and between Apex Global Solutions Inc. ("Provider"), located at 100 Enterprise Way, Wilmington, DE, and Acme Innovations LLC ("Customer"), located at 500 Market St, San Francisco, CA. Contact: legal-contact@acme-innovations.com, Phone: (415) 555-0199, Tax ID / SSN: 123-45-6789.

SECTION 1. TERM AND SERVICES
The initial term of this Agreement shall commence on the Effective Date and shall continue for a period of twelve (12) months. Thereafter, this Agreement shall automatically renew for successive one (1) year terms unless either party provides written notice of non-renewal at least thirty (30) days prior to the expiration of the then-current term.

SECTION 2. INDEMNIFICATION
Customer shall defend, indemnify, and hold harmless Provider, its officers, directors, employees, and agents from and against any and all claims, damages, liabilities, losses, costs, and expenses (including reasonable attorneys' fees) arising out of or resulting from Customer's use of the Services or any breach by Customer of this Agreement. Provider shall have no obligation to indemnify Customer under any circumstances.

SECTION 3. LIMITATION OF LIABILITY
In no event shall Provider's total aggregate cumulative liability under this Agreement exceed the total amounts actually paid by Customer in the preceding twelve (12) months. Neither party shall be liable for any indirect, incidental, special, punitive, or consequential damages.

SECTION 4. GOVERNING LAW AND JURISDICTION
This Agreement and any dispute or controversy arising out of or related to this Agreement shall be governed by, and construed in accordance with, the laws of the State of Delaware, without giving effect to any principles of conflicts of law. The federal and state courts located in New Castle County, Delaware shall have exclusive jurisdiction.

SECTION 5. CONFIDENTIALITY
Recipient agrees to hold Disclosing Party's Confidential Information in strict confidence and not to disclose such Confidential Information to any third party for a period of three (3) years following disclosure, exercising the same degree of care it uses to protect its own confidential materials of like nature.

SECTION 6. TERMINATION
Either party may terminate this Agreement immediately upon written notice if the other party materially breaches any provision of this Agreement and fails to cure such material breach within thirty (30) calendar days of receiving written notice specifying the breach.

SECTION 7. INTELLECTUAL PROPERTY
Customer retains all right, title, and interest in and to Customer Data. Provider retains all intellectual property rights in and to the platform, documentation, and underlying software architectures.
""",
    },
    "high_risk_vendor": {
        "title": "Vendor Unilateral Non-Standard Agreement.txt",
        "file_type": "txt",
        "text": """COMMERCIAL PURCHASE AND SERVICES AGREEMENT

Dated as of August 1, 2026, between CyberTitan Technologies Ltd. ("Vendor") and Client Corp ("Purchaser"). Contact: billing@cybertitan.co.uk, Phone: (212) 555-8833.

1. TERM AND TERMINATION FOR CONVENIENCE
Vendor may terminate this Agreement immediately for convenience at any time without prior written notice and without any refund or liability.

2. UNILATERAL INDEMNITY
Purchaser shall fully indemnify, protect, and hold harmless Vendor against all third-party actions, claims, regulatory penalties, and legal fees. Vendor provides no indemnity whatsoever.

3. UNLIMITED LIABILITY AND CARVE-OUTS
Purchaser's liability under this Agreement shall be completely unlimited. Purchaser waives all rights to cap damages.

4. GOVERNING LAW AND FOREIGN FORUM
This Agreement shall be governed exclusively by the laws of the Bailiwick of Jersey, Channel Islands. The courts of Jersey shall hold exclusive jurisdiction.

5. NON-DISCLOSURE
Purchaser shall keep all Vendor pricing and terms confidential in perpetuity. Vendor shall have no reciprocal confidentiality obligation.
""",
    },
}


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_contract(
    file: UploadFile = File(...),
    title: Optional[str] = Form(None),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    """Upload a contract document (PDF, DOCX, TXT) to the ContractGuard vault."""
    ext = Path(file.filename or "").suffix.lower()
    if ext not in ALLOWED_FILE_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file format '{ext}'. Allowed extensions: {ALLOWED_FILE_EXTENSIONS}",
        )

    contract_title = title or file.filename or "Untitled Contract"
    dest_path = Path(settings.upload_dir) / f"{file.filename}"

    # Save to disk
    try:
        with open(dest_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to write uploaded file to storage: {str(exc)}",
        )

    # Persist in DB
    contract_repo = ContractRepository(db)
    audit_repo = AuditRepository(db)

    contract = contract_repo.create(
        title=contract_title,
        file_path=str(dest_path),
        file_type=ext.lstrip("."),
        owner_id=current_user.id if current_user else None,
        status="uploaded",
    )

    audit_repo.log(
        action="DOCUMENT_UPLOADED",
        details=f"File '{contract_title}' ({ext}) uploaded to vault.",
        contract_id=contract.id,
    )

    return {
        "id": contract.id,
        "title": contract.title,
        "file_path": contract.file_path,
        "file_type": contract.file_type,
        "status": contract.status,
        "created_at": contract.created_at.isoformat(),
        "message": "Document uploaded successfully.",
    }


@router.post("/sample", status_code=status.HTTP_201_CREATED)
def create_sample_contract(
    sample_key: str = Form("msa"),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    """Pre-populate a sample contract into the vault for immediate testing."""
    sample = SAMPLE_CONTRACTS.get(sample_key, SAMPLE_CONTRACTS["msa"])
    file_name = sample["title"]
    dest_path = Path(settings.upload_dir) / file_name

    with open(dest_path, "w", encoding="utf-8") as f:
        f.write(sample["text"])

    contract_repo = ContractRepository(db)
    audit_repo = AuditRepository(db)

    contract = contract_repo.create(
        title=file_name,
        file_path=str(dest_path),
        file_type=sample["file_type"],
        owner_id=current_user.id if current_user else None,
        status="uploaded",
    )

    audit_repo.log(
        action="SAMPLE_CONTRACT_CREATED",
        details=f"Sample contract '{file_name}' populated for testing.",
        contract_id=contract.id,
    )

    return {
        "id": contract.id,
        "title": contract.title,
        "file_path": contract.file_path,
        "file_type": contract.file_type,
        "status": contract.status,
        "created_at": contract.created_at.isoformat(),
        "message": "Sample contract created successfully.",
    }


@router.get("")
def list_contracts(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    """List contracts stored in the vault."""
    contract_repo = ContractRepository(db)
    contracts = contract_repo.list_all(skip=skip, limit=limit)

    results = []
    for c in contracts:
        meta = {}
        if c.metadata_json:
            try:
                meta = json.loads(c.metadata_json)
            except Exception:
                meta = {}

        results.append({
            "id": c.id,
            "title": c.title,
            "file_type": c.file_type,
            "status": c.status,
            "owner_id": c.owner_id,
            "created_at": c.created_at.isoformat(),
            "updated_at": c.updated_at.isoformat(),
            "risk_score_100": meta.get("risk_score_100", 0),
            "severity": meta.get("severity", "low"),
        })

    return {"contracts": results, "total": len(results)}


@router.get("/{contract_id}")
def get_contract(contract_id: int, db: Session = Depends(get_db)):
    """Retrieve full details of a specific contract."""
    contract_repo = ContractRepository(db)
    contract = contract_repo.get_by_id(contract_id)
    if not contract:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Contract #{contract_id} not found",
        )

    meta = {}
    if contract.metadata_json:
        try:
            meta = json.loads(contract.metadata_json)
        except Exception:
            meta = {}

    return {
        "id": contract.id,
        "title": contract.title,
        "file_path": contract.file_path,
        "file_type": contract.file_type,
        "status": contract.status,
        "owner_id": contract.owner_id,
        "created_at": contract.created_at.isoformat(),
        "updated_at": contract.updated_at.isoformat(),
        "metadata": meta,
        "clauses_count": len(contract.clauses),
        "risks_count": len(contract.risks),
        "approvals_count": len(contract.approvals),
    }


@router.delete("/{contract_id}")
def delete_contract(contract_id: int, db: Session = Depends(get_db)):
    """Delete a contract and its associated analysis records from vault."""
    contract_repo = ContractRepository(db)
    success = contract_repo.delete(contract_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Contract #{contract_id} not found",
        )
    return {"success": True, "message": f"Contract #{contract_id} deleted."}
