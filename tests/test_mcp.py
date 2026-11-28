"""Unit tests for external MCP connectors."""
from src.mcp import (
    crm_connector,
    google_drive_connector,
    sharepoint_connector,
    email_connector,
)


def test_crm_connector():
    hc = crm_connector.health_check()
    assert hc["status"] == "healthy"
    assert hc["connector"] == "CRMConnector"

    sync_res = crm_connector.sync_data({
        "contract_id": 101,
        "risk_score": 0.42,
        "decision": "approved",
    })
    assert sync_res["success"] is True
    assert "CRM-DEAL-00101" in sync_res["crm_deal_id"]


def test_google_drive_connector():
    hc = google_drive_connector.health_check()
    assert hc["status"] == "healthy"

    sync_res = google_drive_connector.sync_data({
        "contract_id": 202,
        "file_name": "Review_Report_202.pdf",
    })
    assert sync_res["success"] is True
    assert "drive.google.com" in sync_res["share_link"]


def test_sharepoint_connector():
    hc = sharepoint_connector.health_check()
    assert hc["status"] == "healthy"
    assert "enterprise.sharepoint.com" in hc["tenant"]

    sync_res = sharepoint_connector.sync_data({
        "contract_title": "Enterprise Cloud MSA",
        "version": "v1.2",
    })
    assert sync_res["success"] is True
    assert "SP-DOC-" in sync_res["sp_item_id"]


def test_email_connector():
    hc = email_connector.health_check()
    assert hc["status"] == "healthy"
    assert hc["tls_enabled"] is True

    sync_res = email_connector.sync_data({
        "recipients": ["counsel@firm.com"],
        "subject": "Approval Required: High-Risk SaaS Contract",
    })
    assert sync_res["success"] is True
    assert sync_res["delivery_status"] == "queued"
