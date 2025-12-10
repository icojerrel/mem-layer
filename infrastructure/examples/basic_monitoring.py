"""Example: Basic agent monitoring setup."""

import time
from pathlib import Path

# Add parent directory to path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from infrastructure.observability.logger import AgentLogger
from infrastructure.observability.metrics import MetricsCollector
from infrastructure.observability.tracer import AgentTracer


def simulate_agent_execution():
    """Simulate an agent execution with full observability."""

    # Initialize observability components
    logger = AgentLogger("demo-agent", log_level="INFO")
    tracer = AgentTracer("demo-agent")
    metrics = MetricsCollector("demo-agent")

    logger.info("Starting agent execution demo")

    # Start a trace
    trace_id = tracer.start_trace()
    logger.info("Trace started", trace_id=trace_id)

    # Simulate agent workflow
    with tracer.start_span("user_request_processing") as main_span:
        main_span.set_attribute("request_type", "query")
        metrics.increment_counter("requests_total", labels={"type": "query"})

        # Step 1: Input processing
        with tracer.start_span(
            "input_processing", parent_span_id=main_span.span_id
        ) as span:
            logger.info("Processing user input")
            time.sleep(0.1)  # Simulate processing
            span.add_event("input_validated")

        # Step 2: LLM call
        with tracer.start_span("llm_call", parent_span_id=main_span.span_id) as span:
            logger.info("Making LLM call")

            start_time = time.time()
            time.sleep(0.3)  # Simulate LLM call
            duration = time.time() - start_time

            # Log LLM metrics
            logger.log_llm_call(
                model="gemini-1.5-pro",
                prompt_tokens=150,
                completion_tokens=200,
                duration=duration,
                cost=0.0025,
            )

            metrics.increment_counter("llm_calls_total")
            metrics.record_histogram("llm_tokens", 350, labels={"type": "total"})
            span.set_attribute("model", "gemini-1.5-pro")
            span.set_attribute("tokens", 350)

        # Step 3: Response generation
        with tracer.start_span(
            "response_generation", parent_span_id=main_span.span_id
        ) as span:
            logger.info("Generating response")
            time.sleep(0.05)  # Simulate processing
            span.add_event("response_ready")

        main_span.add_event("request_completed")

    # Export results
    logger.info("Exporting observability data")

    output_dir = Path("./output")
    output_dir.mkdir(exist_ok=True)

    tracer.export_trace(str(output_dir / "trace.json"))
    metrics.export_metrics(str(output_dir / "metrics.json"))

    logger.info("Demo completed successfully")

    # Print summary
    print("\n" + "=" * 60)
    print("🎯 DEMO SUMMARY")
    print("=" * 60)
    print(f"Trace ID: {trace_id}")
    print(f"Total Spans: {len(tracer.spans)}")
    print(f"\nMetrics Summary:")
    summary = metrics.get_summary()
    print(f"  Requests: {summary['counters'].get('requests_total{type=query}', 0)}")
    print(f"  LLM Calls: {summary['counters'].get('llm_calls_total', 0)}")
    print(f"\nOutput files:")
    print(f"  - {output_dir / 'trace.json'}")
    print(f"  - {output_dir / 'metrics.json'}")
    print("=" * 60)


if __name__ == "__main__":
    simulate_agent_execution()
