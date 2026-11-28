"""Email Notification MCP connector."""
from typing import Any, Dict, List
from src.mcp.base_connector import BaseMCPConnector


class EmailNotificationConnector(BaseMCPConnector):
    """Connector dispatching notification emails for approval requests and risk alerts."""

    def __init__(self, is_mock: bool = True):
        super().__init__(name="EmailNotificationConnector", is_mock=is_mock)

    def health_check(self) -> Dict[str, Any]:
        return {
            "connector": self.name,
            "status": "healthy",
            "smtp_relay": "smtp.contractguard.internal:587",
            "tls_enabled": True,
        }

    def sync_data(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        recipients = payload.get("recipients", ["counsel@contractguard.internal"])
        subject = payload.get("subject", "Contract Review Completed")
        return {
            "success": True,
            "message_id": f"msg_{hash(subject) % 1000000}@contractguard.ai",
            "recipients_count": len(recipients),
            "subject": subject,
            "delivery_status": "queued",
        }
