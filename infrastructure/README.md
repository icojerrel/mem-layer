# Agent Engineering Infrastructure

Comprehensive infrastructure for building, monitoring, and refining ADK agents.

## 📁 Structure

```
infrastructure/
├── observability/      # Logging, tracing, and metrics
├── refinement/         # Evaluation and prompt optimization
└── dashboard/          # Visualization and monitoring
```

## 🚀 Quick Start

### Observability

Monitor your agent's performance with structured logging, distributed tracing, and metrics collection.

```python
from infrastructure.observability.logger import AgentLogger
from infrastructure.observability.tracer import AgentTracer
from infrastructure.observability.metrics import MetricsCollector

# Setup logging
logger = AgentLogger("my-agent", log_level="INFO")
logger.info("Agent started", version="1.0")

# Setup tracing
tracer = AgentTracer("my-agent")
tracer.start_trace()

with tracer.start_span("process_request") as span:
    span.set_attribute("user_id", "12345")
    # Your agent logic here
    span.add_event("processing_complete")

# Collect metrics
metrics = MetricsCollector("my-agent")
metrics.increment_counter("requests_total")

with metrics.time_operation("llm_call"):
    # LLM operation
    pass

# Export metrics
metrics.export_metrics("metrics.json")
```

### Refinement

Evaluate and optimize your agent's responses.

```python
from infrastructure.refinement.evaluator import AgentEvaluator, EvaluationDimension
from infrastructure.refinement.prompt_optimizer import PromptOptimizer

# Evaluate agent responses
evaluator = AgentEvaluator(dimensions=[
    EvaluationDimension.RELEVANCE,
    EvaluationDimension.ACCURACY,
    EvaluationDimension.HELPFULNESS
])

evaluation = evaluator.evaluate(
    input_query="What is the capital of France?",
    agent_response="The capital of France is Paris.",
    ground_truth="Paris is the capital of France."
)

print(f"Overall score: {evaluation.overall_score}")
print(f"Relevance: {evaluation.get_dimension_score(EvaluationDimension.RELEVANCE)}")

# Optimize prompts
def evaluation_fn(prompt, test_input):
    # Your evaluation logic
    return 0.8  # Score between 0 and 1

optimizer = PromptOptimizer(evaluation_fn)
best_prompt = optimizer.optimize(
    base_prompt="You are a helpful assistant.",
    test_cases=["query1", "query2", "query3"],
    num_iterations=5
)

print(f"Best prompt: {best_prompt.prompt}")
print(f"Score: {best_prompt.performance_score}")
```

### Dashboard

Visualize and monitor agent performance in real-time.

```python
from infrastructure.dashboard.visualizer import AgentVisualizer
from infrastructure.dashboard.server import DashboardServer

# Create visualizations
visualizer = AgentVisualizer(output_dir="./viz")

# Plot evaluation scores
evaluations = [...]  # Your evaluation results
visualizer.plot_evaluation_scores(evaluations)
visualizer.plot_performance_heatmap(evaluations)

# Create HTML dashboard
visualizer.create_dashboard_html(
    evaluations=evaluations,
    trace_data=trace_data
)

# Run live dashboard server
server = DashboardServer(
    evaluations_file="evaluations.json",
    port=5000
)
server.run()
# Visit http://localhost:5000
```

## 📊 Features

### Observability

- **Structured Logging**: JSON-formatted logs with context
- **Distributed Tracing**: Track request flow through your agent
- **Metrics Collection**: Counters, gauges, histograms, and timers
- **Prometheus Export**: Export metrics in Prometheus format

### Refinement

- **Multi-dimensional Evaluation**: Assess relevance, accuracy, completeness, coherence, helpfulness
- **Automated Prompt Optimization**: Systematically improve prompts
- **Batch Evaluation**: Test multiple cases efficiently
- **Custom Evaluators**: Define your own evaluation criteria

### Dashboard

- **Real-time Monitoring**: Live dashboard with auto-refresh
- **Visualizations**: Charts, heatmaps, and timelines
- **Performance Analytics**: Track trends over time
- **Export Reports**: Generate HTML and image reports

## 🔧 Requirements

```bash
pip install -r requirements.txt
```

Required packages:
- `python-json-logger` - Structured logging
- `matplotlib` - Plotting
- `seaborn` - Enhanced visualizations
- `flask` - Dashboard server
- `numpy` - Numerical operations

## 📖 Examples

See the `examples/` directory for complete examples:

- `examples/basic_monitoring.py` - Basic observability setup
- `examples/evaluate_agent.py` - Agent evaluation workflow
- `examples/optimize_prompts.py` - Prompt optimization example
- `examples/run_dashboard.py` - Dashboard setup and usage

## 🤝 Integration with ADK

This infrastructure is designed to work seamlessly with Google's Agent Development Kit (ADK):

```python
from google.cloud import aiplatform
from infrastructure.observability.logger import AgentLogger
from infrastructure.observability.tracer import AgentTracer

logger = AgentLogger("adk-agent")
tracer = AgentTracer("adk-agent")

# Wrap your ADK agent execution
tracer.start_trace()

with tracer.start_span("agent_execution") as span:
    logger.info("Starting agent execution")

    # Your ADK agent code
    # ...

    logger.info("Agent execution complete")

# Export trace
tracer.export_trace("trace.json")
```

## 📝 Best Practices

1. **Always log agent operations** for debugging and analysis
2. **Use tracing for complex multi-step workflows** to understand bottlenecks
3. **Regularly evaluate agent performance** with diverse test cases
4. **Optimize prompts iteratively** based on evaluation results
5. **Monitor metrics in production** to detect degradation
6. **Export and archive** evaluation results for long-term tracking

## 🔍 Monitoring Production Agents

For production deployments:

1. Enable structured logging with appropriate log levels
2. Export metrics to Prometheus or similar monitoring systems
3. Set up alerts for performance degradation
4. Run periodic evaluations on production traffic samples
5. Use the dashboard for real-time monitoring

## 🐛 Troubleshooting

**Q: Metrics not showing up in dashboard?**
A: Ensure you've called `metrics.export_metrics()` and provided the correct file path to `DashboardServer`.

**Q: Evaluation scores seem incorrect?**
A: Check that you're providing appropriate ground truth data. Consider implementing custom evaluators for domain-specific criteria.

**Q: Dashboard not loading?**
A: Verify Flask is installed and the port is not already in use. Check the console for error messages.

## 📄 License

This infrastructure is provided as-is for use with the Agent Development Kit.

## 🙏 Acknowledgments

Built to support the Google Agent Development Kit (ADK) ecosystem and agent engineering best practices.
