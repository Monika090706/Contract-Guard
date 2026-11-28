"""Full end-to-end integration tests for ContractGuard AI API."""
import io
import pytest


def test_full_end_to_end_pipeline_api(client, sample_txt_file):
    """E2E Test: Register -> Login -> Upload -> Analyze -> Telemetry -> Export PDF/TXT -> Approve."""

    # 1. Register
    reg_payload = {
        "email": "lead_counsel@contractguard.ai",
        "password": "CounselPassword2026!",
        "role": "legal_counsel",
    }
    reg_res = client.post("/api/v1/auth/register", json=reg_payload)
    assert reg_res.status_code == 201
    assert reg_res.json()["email"] == "lead_counsel@contractguard.ai"

    # 2. Login
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": "lead_counsel@contractguard.ai", "password": "CounselPassword2026!"},
    )
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 3. Health Check
    health_res = client.get("/api/v1/health")
    assert health_res.status_code == 200
    assert health_res.json()["status"] in ("healthy", "degraded")

    # 4. Upload Contract
    with open(sample_txt_file, "rb") as f:
        file_bytes = f.read()

    upload_res = client.post(
        "/api/v1/contracts/upload",
        files={"file": ("test_contract.txt", io.BytesIO(file_bytes), "text/plain")},
        data={"title": "Enterprise Cloud MSA 2026"},
        headers=headers,
    )
    assert upload_res.status_code == 201
    contract_id = upload_res.json()["id"]

    # Also test sample contract creation endpoint
    sample_res = client.post(
        "/api/v1/contracts/sample",
        data={"sample_key": "msa"},
        headers=headers,
    )
    assert sample_res.status_code == 201

    # 5. List Contracts
    list_res = client.get("/api/v1/contracts")
    assert list_res.status_code == 200
    assert len(list_res.json()["contracts"]) >= 2

    # 6. Run 9-Agent Pipeline Analysis
    analysis_res = client.post(f"/api/v1/analysis/{contract_id}", headers=headers)
    assert analysis_res.status_code == 200
    analysis_data = analysis_res.json()
    assert analysis_data["success"] is True
    assert analysis_data["status"] == "completed"
    assert len(analysis_data["telemetry"]) == 9
    assert len(analysis_data["clauses"]) >= 1

    # 7. Check Isolated Telemetry Endpoint
    telemetry_res = client.get(f"/api/v1/analysis/{contract_id}/telemetry")
    assert telemetry_res.status_code == 200
    telemetry_records = telemetry_res.json()["telemetry"]
    assert len(telemetry_records) == 9
    for rec in telemetry_records:
        assert "agent_name" in rec
        assert "output_data" in rec
        assert "execution_time_ms" in rec

    # 8. Export Report as PDF
    export_pdf_res = client.get(f"/api/v1/reports/{contract_id}/export?format=pdf")
    assert export_pdf_res.status_code == 200
    assert export_pdf_res.headers["content-type"] == "application/pdf"
    assert len(export_pdf_res.content) > 1000

    # 9. Export Report as TXT
    export_txt_res = client.get(f"/api/v1/reports/{contract_id}/export?format=txt")
    assert export_txt_res.status_code == 200
    assert "text/plain" in export_txt_res.headers["content-type"]
    assert "CONTRACTGUARD AI" in export_txt_res.text

    # 10. Submit Legal Counsel Approval
    approval_payload = {
        "decision": "revision_required",
        "comments": "Issue proposed redlines on unilateral indemnification clause.",
    }
    app_res = client.post(f"/api/v1/approvals/{contract_id}", json=approval_payload, headers=headers)
    assert app_res.status_code == 201
    assert app_res.json()["decision"] == "revision_required"

    # 11. Get Approval History
    app_hist = client.get(f"/api/v1/approvals/{contract_id}")
    assert app_hist.status_code == 200
    assert len(app_hist.json()["approvals"]) >= 1

    # 12. Delete Contract
    del_res = client.delete(f"/api/v1/contracts/{contract_id}", headers=headers)
    assert del_res.status_code == 200
    assert del_res.json()["success"] is True
