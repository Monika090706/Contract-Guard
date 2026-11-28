"""MCP Connectors package."""
from src.mcp.base_connector import BaseMCPConnector
from src.mcp.crm_connector import CRMConnector
from src.mcp.google_drive_connector import GoogleDriveConnector
from src.mcp.sharepoint_connector import SharePointConnector
from src.mcp.email_connector import EmailNotificationConnector

# Instantiate default connector instances
crm_connector = CRMConnector()
google_drive_connector = GoogleDriveConnector()
sharepoint_connector = SharePointConnector()
email_connector = EmailNotificationConnector()

__all__ = [
    "BaseMCPConnector",
    "CRMConnector",
    "GoogleDriveConnector",
    "SharePointConnector",
    "EmailNotificationConnector",
    "crm_connector",
    "google_drive_connector",
    "sharepoint_connector",
    "email_connector",
]
