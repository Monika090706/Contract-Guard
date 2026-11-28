"""ContractGuard AI - Direct CLI Pipeline Runner

Run the full autonomous 9-agent legal review from terminal and export PDF/TXT reports.
Usage:
    python run_pipeline.py
    python run_pipeline.py --sample vendor
    python run_pipeline.py --file path/to/contract.pdf
"""
import argparse
import sys
from pathlib import Path
from sqlalchemy.orm import Session

from src.database.session import SessionLocal, get_engine
from src.database.repositories.contract_repo import ContractRepository
from src.agents.orchestrator import OrchestratorAgent
from src.tools.report_generator import generate_pdf_report, generate_text_report
from src.api.routers.contracts import SAMPLE_CONTRACTS


def main():
    parser = argparse.ArgumentParser(description="ContractGuard AI - Autonomous 9-Agent Legal Review CLI")
    parser.add_argument("--file", type=str, help="Path to contract file (.pdf, .docx, .txt)")
    parser.add_argument(
        "--sample",
        type=str,
        default="msa",
        choices=["msa", "vendor"],
        help="Sample contract to run ('msa' or 'vendor')",
    )
    args = parser.parse_args()

    print("\n" + "=" * 70)
    print("  CONTRACTGUARD AI — AUTONOMOUS MULTI-AGENT LEGAL REVIEW PLATFORM")
    print("=" * 70)

    db: Session = SessionLocal()
    contract_repo = ContractRepository(db)

    # Determine file path
    if args.file:
        file_path = Path(args.file)
        if not file_path.exists():
            print(f"Error: Specified file does not exist: {file_path}")
            sys.exit(1)
        title = file_path.name
        file_type = file_path.suffix.lstrip(".")
    else:
        sample_key = "high_risk_vendor" if args.sample == "vendor" else "msa"
        sample = SAMPLE_CONTRACTS[sample_key]
        title = sample["title"]
        file_type = sample["file_type"]

        # Write sample to storage
        storage_dir = Path("storage/uploads")
        storage_dir.mkdir(parents=True, exist_ok=True)
        file_path = storage_dir / title
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(sample["text"])

    print(f"\n[+] Loading Document: {title} ({file_type.upper()})")

    # Persist in DB
    contract = contract_repo.create(
        title=title,
        file_path=str(file_path),
        file_type=file_type,
        status="processing",
    )
    print(f"[+] Assigned Contract ID: #{contract.id}")

    # Run Orchestrator 9-Agent Pipeline
    print("\n[+] Executing 9 Specialized Autonomous Agents Sequentially:")
    orchestrator = OrchestratorAgent()
    result = orchestrator.execute_and_persist(
        contract_id=contract.id,
        file_path=str(file_path),
        db=db,
    )

    print("\n" + "-" * 70)
    print("  AGENT EXECUTION TELEMETRY")
    print("-" * 70)
    for t in result["telemetry"]:
        name = t["agent_name"].ljust(28)
        ms = f"{t['execution_time_ms']} ms".rjust(8)
        status = t["status"].upper()
        print(f"  • {name} | Status: {status} | Time: {ms}")

    print("\n" + "=" * 70)
    print("  RISK SCORECARD & AUDIT FINDINGS")
    print("=" * 70)
    score = result["overall_score_100"]
    severity = result["severity"].upper()
    print(f"  Overall Risk Score : {score} / 100")
    print(f"  Severity Tier      : [{severity}]")
    print(f"  Clauses Analyzed   : {len(result['clauses'])}")
    print(f"  Redlines Drafted   : {len(result['redlines'])}")
    pii = result["pii_summary"]
    print(f"  PII Scrubbed       : {pii.get('emails',0)} emails, {pii.get('phones',0)} phones, {pii.get('ssns',0)} SSNs")

    if result["redlines"]:
        print("\n" + "-" * 70)
        print("  PROPOSED COUNTER-OFFER REDLINES")
        print("-" * 70)
        for idx, rl in enumerate(result["redlines"], 1):
            tag = rl.get("clause_type", "General").upper()
            print(f"\n  [{idx}] {tag} CLAUSE REDLINE:")
            print(f"      Rationale: {rl.get('rationale')}")
            print(f"      [-] Original:  {rl.get('original')[:160]}...")
            print(f"      [+] Counter:   {rl.get('proposed_redline')[:160]}...")

    print("\n" + "=" * 70)
    print("  EXECUTIVE BRIEFING")
    print("=" * 70)
    print(result["executive_summary"])

    # Export Reports to Disk
    reports_dir = Path("storage/reports")
    reports_dir.mkdir(parents=True, exist_ok=True)

    # 1. Plain Text Report
    txt_path = reports_dir / f"ContractGuard_Report_{contract.id}.txt"
    report_text = generate_text_report({
        "id": contract.id,
        "title": title,
        "risk_score_100": score,
        "severity": severity,
        "executive_summary": result["executive_summary"],
        "clauses": result["clauses"],
        "redlines": result["redlines"],
        "pii_summary": pii,
    })
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(report_text)
    print(f"\n[✓] Plain-Text Report Exported : {txt_path.resolve()}")

    # 2. Corporate PDF Report
    pdf_path = reports_dir / f"ContractGuard_Report_{contract.id}.pdf"
    pdf_bytes = generate_pdf_report({
        "id": contract.id,
        "title": title,
        "risk_score_100": score,
        "severity": severity,
        "executive_summary": result["executive_summary"],
        "clauses": result["clauses"],
        "redlines": result["redlines"],
        "pii_summary": pii,
    })
    with open(pdf_path, "wb") as f:
        f.write(pdf_bytes)
    print(f"[✓] Corporate PDF Report Exported: {pdf_path.resolve()}")

    print("\n" + "=" * 70)
    print("  REVIEW COMPLETE — To view interactive UI, visit http://localhost:8000")
    print("=" * 70 + "\n")
    db.close()


if __name__ == "__main__":
    main()
