"""Advanced logging infrastructure for ADK agents."""

import json
import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

from pythonjsonlogger import jsonlogger


class AgentLogger:
    """Structured logger for ADK agent operations."""

    def __init__(
        self,
        agent_name: str,
        log_dir: Optional[Path] = None,
        log_level: str = "INFO",
        enable_console: bool = True,
        enable_file: bool = True,
    ):
        """
        Initialize the agent logger.

        Args:
            agent_name: Name of the agent for log identification
            log_dir: Directory for log files (default: ./logs)
            log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
            enable_console: Enable console logging
            enable_file: Enable file logging
        """
        self.agent_name = agent_name
        self.log_dir = log_dir or Path("./logs")
        self.log_dir.mkdir(parents=True, exist_ok=True)

        # Create logger
        self.logger = logging.getLogger(f"agent.{agent_name}")
        self.logger.setLevel(getattr(logging, log_level.upper()))
        self.logger.handlers = []  # Clear existing handlers

        # JSON formatter
        formatter = jsonlogger.JsonFormatter(
            "%(timestamp)s %(level)s %(name)s %(message)s %(agent)s"
        )

        # Console handler
        if enable_console:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setFormatter(formatter)
            self.logger.addHandler(console_handler)

        # File handler
        if enable_file:
            log_file = self.log_dir / f"{agent_name}_{datetime.now():%Y%m%d}.jsonl"
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)

    def _add_context(self, extra: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Add agent context to log entries."""
        context = {
            "agent": self.agent_name,
            "timestamp": datetime.utcnow().isoformat(),
        }
        if extra:
            context.update(extra)
        return context

    def debug(self, message: str, **kwargs):
        """Log debug message."""
        self.logger.debug(message, extra=self._add_context(kwargs))

    def info(self, message: str, **kwargs):
        """Log info message."""
        self.logger.info(message, extra=self._add_context(kwargs))

    def warning(self, message: str, **kwargs):
        """Log warning message."""
        self.logger.warning(message, extra=self._add_context(kwargs))

    def error(self, message: str, **kwargs):
        """Log error message."""
        self.logger.error(message, extra=self._add_context(kwargs))

    def critical(self, message: str, **kwargs):
        """Log critical message."""
        self.logger.critical(message, extra=self._add_context(kwargs))

    def log_agent_execution(
        self,
        step: str,
        duration: float,
        input_data: Any,
        output_data: Any,
        metadata: Optional[Dict[str, Any]] = None,
    ):
        """Log a complete agent execution step."""
        log_data = {
            "step": step,
            "duration_seconds": duration,
            "input": str(input_data)[:500],  # Truncate for safety
            "output": str(output_data)[:500],
            "metadata": metadata or {},
        }
        self.info(f"Agent execution step: {step}", **log_data)

    def log_llm_call(
        self,
        model: str,
        prompt_tokens: int,
        completion_tokens: int,
        duration: float,
        cost: Optional[float] = None,
    ):
        """Log LLM API call metrics."""
        log_data = {
            "model": model,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": prompt_tokens + completion_tokens,
            "duration_seconds": duration,
            "cost_usd": cost,
        }
        self.info("LLM API call", **log_data)

    def log_error_with_trace(self, error: Exception, context: Dict[str, Any]):
        """Log error with full context and stack trace."""
        import traceback

        log_data = {
            "error_type": type(error).__name__,
            "error_message": str(error),
            "traceback": traceback.format_exc(),
            "context": context,
        }
        self.error("Agent error occurred", **log_data)
