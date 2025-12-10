"""Visualization tools for agent metrics and performance."""

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import matplotlib.pyplot as plt
import seaborn as sns


class AgentVisualizer:
    """Creates visualizations for agent performance metrics."""

    def __init__(self, output_dir: Optional[Path] = None):
        """
        Initialize visualizer.

        Args:
            output_dir: Directory for saving visualizations
        """
        self.output_dir = output_dir or Path("./visualizations")
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Set style
        sns.set_theme(style="whitegrid")
        plt.rcParams["figure.figsize"] = (12, 6)

    def plot_metrics_timeline(
        self,
        metrics_data: List[Dict[str, Any]],
        metric_name: str,
        title: Optional[str] = None,
    ) -> str:
        """
        Plot a metric over time.

        Args:
            metrics_data: List of metric dictionaries with 'timestamp' and values
            metric_name: Name of the metric to plot
            title: Optional custom title

        Returns:
            Path to saved plot
        """
        timestamps = [datetime.fromisoformat(m["timestamp"]) for m in metrics_data]
        values = [m.get(metric_name, 0) for m in metrics_data]

        plt.figure(figsize=(12, 6))
        plt.plot(timestamps, values, marker="o", linewidth=2, markersize=6)
        plt.title(title or f"{metric_name} Over Time")
        plt.xlabel("Time")
        plt.ylabel(metric_name)
        plt.xticks(rotation=45)
        plt.tight_layout()

        output_file = self.output_dir / f"{metric_name}_timeline.png"
        plt.savefig(output_file, dpi=300, bbox_inches="tight")
        plt.close()

        return str(output_file)

    def plot_evaluation_scores(
        self, evaluations: List[Dict[str, Any]], output_file: Optional[str] = None
    ) -> str:
        """
        Plot evaluation scores across dimensions.

        Args:
            evaluations: List of evaluation results
            output_file: Optional output filename

        Returns:
            Path to saved plot
        """
        if not evaluations:
            raise ValueError("No evaluations provided")

        # Extract dimension scores
        dimensions = list(evaluations[0].get("dimension_scores", {}).keys())
        avg_scores = {}

        for dim in dimensions:
            scores = [
                e.get("dimension_scores", {}).get(dim, {}).get("score", 0)
                for e in evaluations
            ]
            avg_scores[dim] = sum(scores) / len(scores) if scores else 0

        # Create bar plot
        plt.figure(figsize=(10, 6))
        bars = plt.bar(dimensions, avg_scores.values(), color="skyblue", edgecolor="navy")

        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            plt.text(
                bar.get_x() + bar.get_width() / 2.0,
                height,
                f"{height:.2f}",
                ha="center",
                va="bottom",
            )

        plt.title("Average Evaluation Scores by Dimension")
        plt.xlabel("Dimension")
        plt.ylabel("Score")
        plt.ylim(0, 1.0)
        plt.xticks(rotation=45, ha="right")
        plt.tight_layout()

        output_path = (
            Path(output_file)
            if output_file
            else self.output_dir / "evaluation_scores.png"
        )
        plt.savefig(output_path, dpi=300, bbox_inches="tight")
        plt.close()

        return str(output_path)

    def plot_score_distribution(
        self, evaluations: List[Dict[str, Any]], dimension: Optional[str] = None
    ) -> str:
        """
        Plot distribution of scores.

        Args:
            evaluations: List of evaluation results
            dimension: Specific dimension to plot (or overall if None)

        Returns:
            Path to saved plot
        """
        if dimension:
            scores = [
                e.get("dimension_scores", {}).get(dimension, {}).get("score", 0)
                for e in evaluations
            ]
            title = f"Score Distribution - {dimension}"
            filename = f"distribution_{dimension}.png"
        else:
            scores = [e.get("overall_score", 0) for e in evaluations]
            title = "Overall Score Distribution"
            filename = "distribution_overall.png"

        plt.figure(figsize=(10, 6))
        plt.hist(scores, bins=20, color="lightblue", edgecolor="black", alpha=0.7)
        plt.axvline(
            sum(scores) / len(scores), color="red", linestyle="--", label="Mean"
        )
        plt.title(title)
        plt.xlabel("Score")
        plt.ylabel("Frequency")
        plt.legend()
        plt.tight_layout()

        output_file = self.output_dir / filename
        plt.savefig(output_file, dpi=300, bbox_inches="tight")
        plt.close()

        return str(output_file)

    def plot_performance_heatmap(
        self, evaluations: List[Dict[str, Any]]
    ) -> str:
        """
        Create a heatmap of performance across test cases and dimensions.

        Args:
            evaluations: List of evaluation results

        Returns:
            Path to saved plot
        """
        import numpy as np

        if not evaluations:
            raise ValueError("No evaluations provided")

        # Extract data
        dimensions = list(evaluations[0].get("dimension_scores", {}).keys())
        data = []

        for eval_result in evaluations:
            row = [
                eval_result.get("dimension_scores", {}).get(dim, {}).get("score", 0)
                for dim in dimensions
            ]
            data.append(row)

        # Create heatmap
        plt.figure(figsize=(12, max(8, len(evaluations) * 0.3)))
        sns.heatmap(
            data,
            xticklabels=dimensions,
            yticklabels=[f"Test {i+1}" for i in range(len(evaluations))],
            annot=True,
            fmt=".2f",
            cmap="RdYlGn",
            vmin=0,
            vmax=1,
            cbar_kws={"label": "Score"},
        )
        plt.title("Performance Heatmap: Test Cases vs Dimensions")
        plt.xlabel("Dimension")
        plt.ylabel("Test Case")
        plt.tight_layout()

        output_file = self.output_dir / "performance_heatmap.png"
        plt.savefig(output_file, dpi=300, bbox_inches="tight")
        plt.close()

        return str(output_file)

    def plot_trace_waterfall(self, trace_data: Dict[str, Any]) -> str:
        """
        Create a waterfall chart of trace spans.

        Args:
            trace_data: Trace data with spans

        Returns:
            Path to saved plot
        """
        spans = trace_data.get("spans", [])
        if not spans:
            raise ValueError("No spans in trace data")

        # Sort spans by start time
        sorted_spans = sorted(
            spans,
            key=lambda s: datetime.fromisoformat(s["start_time"])
            if s["start_time"]
            else datetime.min,
        )

        # Prepare data
        names = [s["name"] for s in sorted_spans]
        start_times = [
            datetime.fromisoformat(s["start_time"]) for s in sorted_spans
        ]
        durations = [s.get("duration", 0) for s in sorted_spans]

        # Calculate relative positions
        min_time = min(start_times)
        starts = [(t - min_time).total_seconds() for t in start_times]

        # Create horizontal bar chart
        fig, ax = plt.subplots(figsize=(14, max(8, len(spans) * 0.5)))

        colors = plt.cm.Set3(range(len(names)))
        bars = ax.barh(names, durations, left=starts, color=colors, alpha=0.8)

        # Add duration labels
        for i, (bar, duration) in enumerate(zip(bars, durations)):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_y() + bar.get_height() / 2,
                f"{duration:.3f}s",
                ha="center",
                va="center",
                fontsize=8,
            )

        ax.set_xlabel("Time (seconds)")
        ax.set_ylabel("Span")
        ax.set_title(f"Trace Waterfall - {trace_data.get('trace_id', 'Unknown')}")
        plt.tight_layout()

        output_file = self.output_dir / "trace_waterfall.png"
        plt.savefig(output_file, dpi=300, bbox_inches="tight")
        plt.close()

        return str(output_file)

    def create_dashboard_html(
        self,
        metrics_data: Optional[List[Dict[str, Any]]] = None,
        evaluations: Optional[List[Dict[str, Any]]] = None,
        trace_data: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Create an HTML dashboard with all visualizations.

        Args:
            metrics_data: Metrics time series data
            evaluations: Evaluation results
            trace_data: Trace data

        Returns:
            Path to HTML dashboard
        """
        html_content = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Agent Performance Dashboard</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .header {
            background-color: #2c3e50;
            color: white;
            padding: 20px;
            border-radius: 5px;
            margin-bottom: 20px;
        }
        .section {
            background-color: white;
            padding: 20px;
            margin-bottom: 20px;
            border-radius: 5px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .section h2 {
            color: #2c3e50;
            border-bottom: 2px solid #3498db;
            padding-bottom: 10px;
        }
        .visualization {
            margin: 20px 0;
            text-align: center;
        }
        .visualization img {
            max-width: 100%;
            height: auto;
            border: 1px solid #ddd;
            border-radius: 4px;
        }
        .metric {
            display: inline-block;
            margin: 10px;
            padding: 15px;
            background-color: #ecf0f1;
            border-radius: 5px;
        }
        .metric-value {
            font-size: 24px;
            font-weight: bold;
            color: #2c3e50;
        }
        .metric-label {
            font-size: 14px;
            color: #7f8c8d;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>🤖 Agent Performance Dashboard</h1>
        <p>Generated: {timestamp}</p>
    </div>
""".format(
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )

        # Add evaluations section
        if evaluations:
            avg_score = sum(e.get("overall_score", 0) for e in evaluations) / len(
                evaluations
            )
            html_content += f"""
    <div class="section">
        <h2>📊 Evaluation Summary</h2>
        <div class="metric">
            <div class="metric-value">{len(evaluations)}</div>
            <div class="metric-label">Total Evaluations</div>
        </div>
        <div class="metric">
            <div class="metric-value">{avg_score:.2f}</div>
            <div class="metric-label">Average Score</div>
        </div>
"""

            # Generate and add visualizations
            try:
                score_plot = self.plot_evaluation_scores(evaluations)
                html_content += f"""
        <div class="visualization">
            <h3>Evaluation Scores by Dimension</h3>
            <img src="{Path(score_plot).name}" alt="Evaluation Scores">
        </div>
"""
            except Exception as e:
                html_content += f"<p>Error generating evaluation plot: {e}</p>"

            html_content += "    </div>\n"

        # Add trace section
        if trace_data:
            html_content += """
    <div class="section">
        <h2>🔍 Trace Analysis</h2>
"""
            try:
                trace_plot = self.plot_trace_waterfall(trace_data)
                html_content += f"""
        <div class="visualization">
            <h3>Trace Waterfall</h3>
            <img src="{Path(trace_plot).name}" alt="Trace Waterfall">
        </div>
"""
            except Exception as e:
                html_content += f"<p>Error generating trace plot: {e}</p>"

            html_content += "    </div>\n"

        html_content += """
</body>
</html>
"""

        # Save HTML file
        output_file = self.output_dir / "dashboard.html"
        with open(output_file, "w") as f:
            f.write(html_content)

        return str(output_file)
