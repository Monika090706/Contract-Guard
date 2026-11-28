"""Base abstract class for external MCP connectors."""
from abc import ABC, abstractmethod
from typing import Any, Dict


class BaseMCPConnector(ABC):
    """Abstract interface for external system connectors."""

    def __init__(self, name: str, is_mock: bool = True):
        self.name = name
        self.is_mock = is_mock

    @abstractmethod
    def health_check(self) -> Dict[str, Any]:
        """Check connection status with the remote service."""
        pass

    @abstractmethod
    def sync_data(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Send or synchronize contract data with external platform."""
        pass
