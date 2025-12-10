"""Metrics collection and aggregation for ADK agents."""

import time
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional


@dataclass
class MetricValue:
    """Represents a single metric value with timestamp."""

    value: float
    timestamp: float
    labels: Dict[str, str] = field(default_factory=dict)


class MetricsCollector:
    """Collector for agent performance metrics."""

    def __init__(self, agent_name: str):
        """
        Initialize metrics collector.

        Args:
            agent_name: Name of the agent
        """
        self.agent_name = agent_name
        self.counters: Dict[str, float] = defaultdict(float)
        self.gauges: Dict[str, float] = defaultdict(float)
        self.histograms: Dict[str, List[MetricValue]] = defaultdict(list)
        self.timers: Dict[str, List[float]] = defaultdict(list)

    def increment_counter(self, name: str, value: float = 1.0, labels: Optional[Dict[str, str]] = None):
        """Increment a counter metric."""
        key = self._make_key(name, labels)
        self.counters[key] += value

    def set_gauge(self, name: str, value: float, labels: Optional[Dict[str, str]] = None):
        """Set a gauge metric."""
        key = self._make_key(name, labels)
        self.gauges[key] = value

    def record_histogram(
        self, name: str, value: float, labels: Optional[Dict[str, str]] = None
    ):
        """Record a value in a histogram."""
        key = self._make_key(name, labels)
        metric = MetricValue(
            value=value, timestamp=time.time(), labels=labels or {}
        )
        self.histograms[key].append(metric)

    def time_operation(self, name: str, labels: Optional[Dict[str, str]] = None):
        """Context manager to time an operation."""
        from contextlib import contextmanager

        @contextmanager
        def timer():
            start = time.time()
            try:
                yield
            finally:
                duration = time.time() - start
                key = self._make_key(name, labels)
                self.timers[key].append(duration)
                self.record_histogram(f"{name}_duration", duration, labels)

        return timer()

    def _make_key(self, name: str, labels: Optional[Dict[str, str]] = None) -> str:
        """Create a unique key for metric with labels."""
        if not labels:
            return name
        label_str = ",".join(f"{k}={v}" for k, v in sorted(labels.items()))
        return f"{name}{{{label_str}}}"

    def get_summary(self) -> Dict[str, Any]:
        """Get a summary of all metrics."""
        summary = {
            "agent": self.agent_name,
            "timestamp": datetime.utcnow().isoformat(),
            "counters": dict(self.counters),
            "gauges": dict(self.gauges),
            "histograms": {},
            "timers": {},
        }

        # Compute histogram statistics
        for key, values in self.histograms.items():
            if values:
                vals = [v.value for v in values]
                summary["histograms"][key] = {
                    "count": len(vals),
                    "sum": sum(vals),
                    "min": min(vals),
                    "max": max(vals),
                    "mean": sum(vals) / len(vals),
                    "p50": self._percentile(vals, 50),
                    "p95": self._percentile(vals, 95),
                    "p99": self._percentile(vals, 99),
                }

        # Compute timer statistics
        for key, durations in self.timers.items():
            if durations:
                summary["timers"][key] = {
                    "count": len(durations),
                    "total": sum(durations),
                    "min": min(durations),
                    "max": max(durations),
                    "mean": sum(durations) / len(durations),
                    "p50": self._percentile(durations, 50),
                    "p95": self._percentile(durations, 95),
                    "p99": self._percentile(durations, 99),
                }

        return summary

    @staticmethod
    def _percentile(values: List[float], percentile: int) -> float:
        """Calculate percentile of values."""
        sorted_values = sorted(values)
        index = int(len(sorted_values) * percentile / 100)
        return sorted_values[min(index, len(sorted_values) - 1)]

    def export_metrics(self, output_file: str):
        """Export metrics summary to JSON file."""
        import json

        with open(output_file, "w") as f:
            json.dump(self.get_summary(), f, indent=2)

    def reset(self):
        """Reset all metrics."""
        self.counters.clear()
        self.gauges.clear()
        self.histograms.clear()
        self.timers.clear()


# Prometheus-style metrics exporter
class PrometheusExporter:
    """Export metrics in Prometheus format."""

    @staticmethod
    def export(collector: MetricsCollector) -> str:
        """Export metrics in Prometheus text format."""
        lines = []
        timestamp = int(time.time() * 1000)

        # Export counters
        for key, value in collector.counters.items():
            lines.append(f"# TYPE {key} counter")
            lines.append(f"{key} {value} {timestamp}")

        # Export gauges
        for key, value in collector.gauges.items():
            lines.append(f"# TYPE {key} gauge")
            lines.append(f"{key} {value} {timestamp}")

        # Export histograms
        for key, values in collector.histograms.items():
            if values:
                lines.append(f"# TYPE {key} histogram")
                vals = [v.value for v in values]
                lines.append(f"{key}_count {len(vals)} {timestamp}")
                lines.append(f"{key}_sum {sum(vals)} {timestamp}")

        return "\n".join(lines)
