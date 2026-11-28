# ContractGuard AI — Autonomous Multi-Agent Legal Review Platform

ContractGuard AI is a production-ready, autonomous multi-agent legal review and risk intelligence platform. It analyzes legal agreements, redacts sensitive Personally Identifiable Information (PII), validates internal corporate governance policies, matches clauses against institutional precedents in ChromaDB, computes actuarial risk scores, drafts side-by-side counter-offer redlines, and compiles C-suite executive briefings.

Reports can be exported as downloadable corporate PDFs (via ReportLab) and plain text (.txt). Each agent's isolated work and telemetry can be inspected directly in the dark glassmorphic Single Page Application.

---

## Architecture Overview

```
contractguard-ai/
├── src/
│   ├── agents/
│   │   ├── base/               # BaseAgent parent class with isolated telemetry tracking
│   │   ├── orchestrator/       # Sequential master coordinator
│   │   ├── document_intake/    # File validation & SHA-256 hashing
│   │   ├── contract_parsing/   # PDF/DOCX/TXT text extraction & OCR
│   │   ├── security_audit/     # PII identification & redaction
│   │   ├── clause_extraction/  # Clause boundary extraction & type tagging
│   │   ├── compliance/         # Internal legal policy rule validation
│   │   ├── historical_comparison/# ChromaDB precedent similarity checks
│   │   ├── risk_assessment/    # Mathematical risk scoring (0.0 - 1.0)
│   │   ├── negotiation/        # Side-by-side redline recommendations
│   │   └── executive_summary/  # C-suite executive briefing compiler
│   ├── api/
│   │   ├── dependencies.py     # Auth & DB injection helpers
│   │   ├── main.py             # FastAPI entrypoint & static mount
│   │   ├── middleware.py       # Security headers & error handler
│   │   └── routers/
│   │       ├── auth.py         # /register & /token endpoints
│   │       ├── contracts.py    # /upload & /contracts listing
│   │       ├── analysis.py     # /analysis/{id} pipeline trigger & telemetry
│   │       ├── reports.py      # /reports/{id} & /reports/{id}/export (PDF/TXT)
│   │       ├── approval.py     # /approvals/{id} decision workflow
│   │       └── health.py       # /health heartbeat endpoint
│   ├── config/
│   │   ├── constants.py        # Severity thresholds & user roles
│   │   ├── logging_config.py   # Colored logging setup
│   │   └── settings.py         # Pydantic BaseSettings (.env loader)
│   ├── database/
│   │   ├── base.py             # SQLAlchemy DeclarativeBase
│   │   ├── session.py          # Session factory with SQLite fallback
│   │   ├── models/             # User, Contract, Clause, Risk, Approval, AuditLog
│   │   └── repositories/       # CRUD repositories for all models
│   ├── mcp/                    # Connectors for CRM, Google Drive, SharePoint, Email
│   ├── security/               # auth.py, jwt_handler.py, pii_masking.py, rbac.py
│   ├── skills/                 # Modular NLP, OCR, and classification skills
│   ├── static/
│   │   ├── index.html          # Dark glassmorphism dashboard UI
│   │   ├── style.css           # Modern dark styling, badges, and layout
│   │   └── app.js              # Live stepper, agent inspector, redlines, and export
│   ├── tools/                  # pdf_parser, docx_parser, risk_calculator, report_generator
│   └── vectorstore/            # chroma_client.py
├── tests/
│   ├── conftest.py             # Test database and client fixtures
│   ├── test_agents.py          # Isolated agent tests & orchestrator execution
│   ├── test_api.py             # Full end-to-end integration test
│   ├── test_database.py        # Database models and CRUD operations
│   ├── test_mcp.py             # External MCP connector tests
│   ├── test_security.py        # Passwords, JWT, and PII masking tests
│   └── test_skills.py          # Entity extraction and clause classification
├── requirements.txt
├── pyproject.toml
└── Dockerfile
```

---

## The 9 Specialized Agents

1. **Document Intake Agent (`DocumentIntakeAgent`):** Validates file formats (`.pdf`, `.docx`, `.txt`), verifies maximum file size constraint (25MB), and computes a SHA-256 cryptographic checksum.
2. **Contract Parsing Agent (`ContractParsingAgent`):** Extracts raw text from multi-format files using PyPDF, pdfplumber, and python-docx, with graceful OCR fallback using pytesseract.
3. **Security Audit Agent (`SecurityAuditAgent`):** Identifies confidential Personally Identifiable Information (PII) including email addresses, Social Security Numbers, phone numbers, and payment cards, applying redaction tokens (`[REDACTED_...]`) and generating an immutable audit trail.
4. **Clause Extraction Agent (`ClauseExtractionAgent`):** Segments agreements into structural clauses and classifies types (`term`, `indemnity`, `liability`, `governing_law`, `confidentiality`, `termination`, `intellectual_property`, `warranty`, `payment`, `other`).
5. **Compliance Agent (`ComplianceAgent`):** Audits clauses against internal corporate policies (e.g., mandates Delaware/California governing law, enforces bilateral mutual indemnity, checks 12-month liability caps).
6. **Historical Comparison Agent (`HistoricalComparisonAgent`):** Queries persistent ChromaDB vector embeddings against approved institutional precedents to compute semantic similarity distances.
7. **Risk Assessment Agent (`RiskAssessmentAgent`):** Uses `RiskCalculator` to compute weighted actuarial risk scores (0.0 to 1.0) and assigns severity tiers (`low`, `medium`, `high`, `critical`).
8. **Negotiation Agent (`NegotiationAgent`):** Drafts proposed counter-offer redlines for high-risk clauses with specific text insertions, deletions, and commercial rationale.
9. **Executive Summary Agent (`ExecutiveSummaryAgent`):** Compiles findings into an executive briefing in Markdown for C-suite and General Counsel leadership.

---

## Quick Start & Running Locally

### 1. Start the Server
Launch the server using the virtual environment:
```powershell
.\.venv\Scripts\python.exe -m uvicorn src.api.main:app --reload --host 127.0.0.1 --port 8000
```
Or simply double-click / run:
```cmd
run.bat
```

### 2. Access the Dashboard
Open your web browser and navigate to:
```
http://localhost:8000/static/index.html
```
(Visiting `http://localhost:8000/` will also automatically redirect to `/static/index.html`).

### 3. Default Demo Accounts
Pre-seeded credentials for instant login:
- **Legal Counsel:** `counsel@contractguard.ai` / `CounselPass2026!`
- **Administrator:** `admin@contractguard.ai` / `AdminPass2026!`

---

## Running the Automated Test Suite

To run all 31 unit and integration tests with coverage reporting:
```powershell
.\.venv\Scripts\pytest.exe -v --cov=src --cov-report=term-missing
```

Coverage is verified at **82%** with **31 passed tests and 0 failures**.

---

## API Endpoints Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/health` | System health heartbeat, database, and vector store status |
| `POST` | `/api/v1/auth/register` | Register a new user |
| `POST` | `/api/v1/auth/login` | JSON login returning JWT bearer token |
| `POST` | `/api/v1/auth/token` | OAuth2 password form login |
| `GET` | `/api/v1/auth/me` | Current authenticated user profile |
| `POST` | `/api/v1/contracts/upload` | Multipart file upload (PDF, DOCX, TXT) |
| `POST` | `/api/v1/contracts/sample` | Pre-populate a test contract (SaaS MSA or High-Risk Vendor) |
| `GET` | `/api/v1/contracts` | List all contracts in vault |
| `GET` | `/api/v1/contracts/{id}` | Retrieve contract metadata and clauses |
| `DELETE` | `/api/v1/contracts/{id}` | Delete contract and associated analysis |
| `POST` | `/api/v1/analysis/{id}` | Execute autonomous 9-agent pipeline |
| `GET` | `/api/v1/analysis/{id}` | Retrieve analysis results |
| `GET` | `/api/v1/analysis/{id}/telemetry` | Retrieve isolated agent telemetry records |
| `GET` | `/api/v1/reports/{id}` | Retrieve JSON analysis report |
| `GET` | `/api/v1/reports/{id}/export?format=pdf` | Download formatted ReportLab corporate PDF report |
| `GET` | `/api/v1/reports/{id}/export?format=txt` | Download plain-text audit report |
| `POST` | `/api/v1/approvals/{id}` | Submit legal counsel decision (`approved`, `rejected`, `revision_required`) |
| `GET` | `/api/v1/approvals/{id}` | Retrieve contract approval decision history |
