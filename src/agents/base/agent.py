"""BaseAgent class providing isolated execution telemetry and timing."""
import time
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from pydantic import BaseModel
from src.config.logging_config import logger


class AgentTelemetry(BaseModel):
    """Isolated telemetry model capturing agent execution metrics."""

    agent_name: str
    role: str
    status: str
    input_summary: str
    output_data: Dict[str, Any]
    execution_time_ms: int


class BaseAgent(ABC):
    """Parent class for all ContractGuard specialized legal review agents."""

    def __init__(self, name: str, role: str):
        self.name = name
        self.role = role
        self.telemetry: Optional[AgentTelemetry] = None

    @abstractmethod
    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the agent's core legal processing logic."""
        pass

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Run agent with telemetry tracking and execution time measurement."""
        start_time = time.perf_counter()
        logger.info("Executing Agent: [%s - %s]", self.name, self.role)

        input_summary = self._summarize_input(context)
        status = "completed"
        output_data: Dict[str, Any] = {}

        try:
            output_data = self.process(context)
        except Exception as exc:
            logger.error("Error in %s: %s", self.name, exc, exc_info=True)
            status = "failed"
            output_data = {"error": str(exc)}
            raise exc
        finally:
            elapsed_ms = int((time.perf_counter() - start_time) * 1000)
            self.telemetry = AgentTelemetry(
                agent_name=self.name,
                role=self.role,
                status=status,
                input_summary=input_summary,
                output_data=output_data,
                execution_time_ms=max(1, elapsed_ms),
            )
            logger.info(
                "Completed Agent: [%s] in %dms (Status: %s)",
                self.name,
                elapsed_ms,
                status,
            )

        return output_data

    def _summarize_input(self, context: Dict[str, Any]) -> str:
        """Generate human-readable summary of the input payload."""
        if "file_path" in context:
            return f"File: {context.get('file_path')} ({context.get('file_type', 'unknown')})"
        elif "clauses" in context:
            return f"{len(context['clauses'])} clauses received for analysis"
        elif "raw_text" in context:
            return f"Text content ({len(context['raw_text'])} characters)"
        return "Standard pipeline context"

    def get_telemetry(self) -> Dict[str, Any]:
        """Return serialized telemetry dict."""
        if self.telemetry:
            return self.telemetry.model_dump()
        return {
            "agent_name": self.name,
            "role": self.role,
            "status": "not_started",
            "input_summary": "None",
            "output_data": {},
            "execution_time_ms": 0,
        }
