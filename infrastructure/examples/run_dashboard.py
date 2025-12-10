"""Example: Run the monitoring dashboard."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from infrastructure.dashboard.server import DashboardServer


def run_dashboard():
    """Run the agent monitoring dashboard."""

    print("\n" + "=" * 60)
    print("🚀 STARTING AGENT MONITORING DASHBOARD")
    print("=" * 60)
    print("\nThis dashboard will monitor:")
    print("  - Agent performance metrics")
    print("  - Evaluation results")
    print("  - Real-time status")
    print("\nBefore running the dashboard:")
    print("  1. Generate some evaluation data:")
    print("     python infrastructure/examples/evaluate_agent.py")
    print("  2. Generate some metrics:")
    print("     python infrastructure/examples/basic_monitoring.py")
    print("\n" + "=" * 60)

    # Setup dashboard server
    output_dir = Path("./output")

    server = DashboardServer(
        evaluations_file=output_dir / "evaluations.json"
        if (output_dir / "evaluations.json").exists()
        else None,
        metrics_file=output_dir / "metrics.json"
        if (output_dir / "metrics.json").exists()
        else None,
        port=5000,
    )

    print("\n📊 Dashboard will be available at: http://localhost:5000")
    print("📡 API endpoints:")
    print("  - http://localhost:5000/api/health")
    print("  - http://localhost:5000/api/metrics")
    print("  - http://localhost:5000/api/evaluations")
    print("\nPress Ctrl+C to stop the server")
    print("=" * 60 + "\n")

    try:
        server.run(debug=True)
    except KeyboardInterrupt:
        print("\n\n🛑 Dashboard server stopped")


if __name__ == "__main__":
    run_dashboard()
