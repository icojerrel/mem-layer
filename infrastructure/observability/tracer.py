"""Distributed tracing for ADK agents."""

import time
import uuid
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional


@dataclass
class Span:
    """Represents a single trace span."""

    span_id: str
    trace_id: str
    parent_span_id: Optional[str]
    name: str
    start_time: float
    end_time: Optional[float] = None
    duration: Optional[float] = None
    attributes: Dict[str, Any] = field(default_factory=dict)
    events: List[Dict[str, Any]] = field(default_factory=list)
    status: str = "OK"

    def finish(self):
        """Mark span as finished."""
        self.end_time = time.time()
        self.duration = self.end_time - self.start_time

    def add_event(self, name: str, attributes: Optional[Dict[str, Any]] = None):
        """Add an event to the span."""
        event = {
            "name": name,
            "timestamp": time.time(),
            "attributes": attributes or {},
        }
        self.events.append(event)

    def set_attribute(self, key: str, value: Any):
        """Set a span attribute."""
        self.attributes[key] = value

    def to_dict(self) -> Dict[str, Any]:
        """Convert span to dictionary."""
        return {
            "span_id": self.span_id,
            "trace_id": self.trace_id,
            "parent_span_id": self.parent_span_id,
            "name": self.name,
            "start_time": datetime.fromtimestamp(self.start_time).isoformat(),
            "end_time": datetime.fromtimestamp(self.end_time).isoformat()
            if self.end_time
            else None,
            "duration": self.duration,
            "attributes": self.attributes,
            "events": self.events,
            "status": self.status,
        }


class AgentTracer:
    """Tracer for ADK agent operations."""

    def __init__(self, service_name: str):
        """
        Initialize the tracer.

        Args:
            service_name: Name of the service/agent being traced
        """
        self.service_name = service_name
        self.spans: List[Span] = []
        self.active_spans: Dict[str, Span] = {}
        self.current_trace_id: Optional[str] = None

    def start_trace(self, trace_id: Optional[str] = None) -> str:
        """Start a new trace."""
        self.current_trace_id = trace_id or str(uuid.uuid4())
        return self.current_trace_id

    @contextmanager
    def start_span(
        self,
        name: str,
        parent_span_id: Optional[str] = None,
        attributes: Optional[Dict[str, Any]] = None,
    ):
        """
        Start a new span within the current trace.

        Args:
            name: Name of the span
            parent_span_id: ID of parent span if any
            attributes: Initial span attributes

        Yields:
            The created span
        """
        if not self.current_trace_id:
            self.start_trace()

        span = Span(
            span_id=str(uuid.uuid4()),
            trace_id=self.current_trace_id,
            parent_span_id=parent_span_id,
            name=name,
            start_time=time.time(),
            attributes=attributes or {},
        )

        self.active_spans[span.span_id] = span

        try:
            yield span
        except Exception as e:
            span.status = "ERROR"
            span.set_attribute("error.type", type(e).__name__)
            span.set_attribute("error.message", str(e))
            raise
        finally:
            span.finish()
            self.spans.append(span)
            del self.active_spans[span.span_id]

    def get_trace_data(self) -> List[Dict[str, Any]]:
        """Get all spans as serializable dictionaries."""
        return [span.to_dict() for span in self.spans]

    def export_trace(self, output_file: str):
        """Export trace data to a JSON file."""
        import json

        trace_data = {
            "service_name": self.service_name,
            "trace_id": self.current_trace_id,
            "spans": self.get_trace_data(),
        }

        with open(output_file, "w") as f:
            json.dump(trace_data, f, indent=2)

    def clear(self):
        """Clear all trace data."""
        self.spans.clear()
        self.active_spans.clear()
        self.current_trace_id = None
