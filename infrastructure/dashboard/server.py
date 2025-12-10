"""Web server for real-time agent monitoring dashboard."""

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from flask import Flask, jsonify, render_template_string, request


class DashboardServer:
    """Real-time dashboard server for agent monitoring."""

    def __init__(
        self,
        metrics_file: Optional[Path] = None,
        evaluations_file: Optional[Path] = None,
        port: int = 5000,
    ):
        """
        Initialize dashboard server.

        Args:
            metrics_file: Path to metrics JSON file
            evaluations_file: Path to evaluations JSON file
            port: Port to run server on
        """
        self.app = Flask(__name__)
        self.metrics_file = metrics_file
        self.evaluations_file = evaluations_file
        self.port = port

        self._setup_routes()

    def _setup_routes(self):
        """Setup Flask routes."""

        @self.app.route("/")
        def index():
            """Main dashboard page."""
            return render_template_string(self._get_dashboard_template())

        @self.app.route("/api/metrics")
        def get_metrics():
            """API endpoint for metrics data."""
            if self.metrics_file and self.metrics_file.exists():
                with open(self.metrics_file) as f:
                    return jsonify(json.load(f))
            return jsonify({"error": "No metrics data available"})

        @self.app.route("/api/evaluations")
        def get_evaluations():
            """API endpoint for evaluations data."""
            if self.evaluations_file and self.evaluations_file.exists():
                with open(self.evaluations_file) as f:
                    return jsonify(json.load(f))
            return jsonify({"error": "No evaluations data available"})

        @self.app.route("/api/health")
        def health():
            """Health check endpoint."""
            return jsonify(
                {
                    "status": "healthy",
                    "timestamp": datetime.utcnow().isoformat(),
                    "metrics_available": self.metrics_file is not None
                    and self.metrics_file.exists(),
                    "evaluations_available": self.evaluations_file is not None
                    and self.evaluations_file.exists(),
                }
            )

    def _get_dashboard_template(self) -> str:
        """Get HTML template for dashboard."""
        return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Agent Monitoring Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1400px;
            margin: 0 auto;
        }
        .header {
            background: rgba(255, 255, 255, 0.95);
            padding: 30px;
            border-radius: 15px;
            margin-bottom: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }
        .header h1 {
            color: #2c3e50;
            margin-bottom: 10px;
        }
        .header .subtitle {
            color: #7f8c8d;
            font-size: 14px;
        }
        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }
        .card {
            background: rgba(255, 255, 255, 0.95);
            padding: 25px;
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }
        .card h2 {
            color: #2c3e50;
            margin-bottom: 20px;
            font-size: 18px;
            border-bottom: 2px solid #3498db;
            padding-bottom: 10px;
        }
        .metric {
            text-align: center;
            padding: 20px;
        }
        .metric-value {
            font-size: 48px;
            font-weight: bold;
            color: #3498db;
            margin-bottom: 10px;
        }
        .metric-label {
            color: #7f8c8d;
            font-size: 14px;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        .status {
            display: inline-block;
            padding: 5px 15px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: bold;
        }
        .status.online {
            background: #2ecc71;
            color: white;
        }
        .status.offline {
            background: #e74c3c;
            color: white;
        }
        .chart-container {
            position: relative;
            height: 300px;
            margin-top: 20px;
        }
        .refresh-btn {
            background: #3498db;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 5px;
            cursor: pointer;
            font-size: 14px;
            transition: background 0.3s;
        }
        .refresh-btn:hover {
            background: #2980b9;
        }
        .table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }
        .table th {
            background: #ecf0f1;
            padding: 12px;
            text-align: left;
            font-weight: 600;
            color: #2c3e50;
        }
        .table td {
            padding: 12px;
            border-bottom: 1px solid #ecf0f1;
        }
        .table tr:hover {
            background: #f8f9fa;
        }
        .score-bar {
            height: 20px;
            background: #ecf0f1;
            border-radius: 10px;
            overflow: hidden;
        }
        .score-fill {
            height: 100%;
            background: linear-gradient(90deg, #e74c3c 0%, #f39c12 50%, #2ecc71 100%);
            transition: width 0.3s;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🤖 Agent Monitoring Dashboard</h1>
            <p class="subtitle">Real-time performance monitoring and analytics</p>
            <p class="subtitle">Last updated: <span id="lastUpdate">Never</span></p>
            <button class="refresh-btn" onclick="refreshData()">🔄 Refresh Data</button>
        </div>

        <div class="grid">
            <div class="card">
                <h2>📊 System Status</h2>
                <div id="systemStatus">
                    <div class="metric">
                        <div class="metric-value">--</div>
                        <div class="metric-label">Status</div>
                    </div>
                </div>
            </div>

            <div class="card">
                <h2>📈 Performance Metrics</h2>
                <div id="performanceMetrics">
                    <div class="metric">
                        <div class="metric-value">--</div>
                        <div class="metric-label">Average Score</div>
                    </div>
                </div>
            </div>

            <div class="card">
                <h2>🎯 Evaluations</h2>
                <div id="evaluationStats">
                    <div class="metric">
                        <div class="metric-value">--</div>
                        <div class="metric-label">Total Tests</div>
                    </div>
                </div>
            </div>
        </div>

        <div class="card">
            <h2>📊 Evaluation Scores by Dimension</h2>
            <div class="chart-container">
                <canvas id="scoresChart"></canvas>
            </div>
        </div>

        <div class="card">
            <h2>📋 Recent Evaluations</h2>
            <table class="table" id="evaluationsTable">
                <thead>
                    <tr>
                        <th>Test Case</th>
                        <th>Overall Score</th>
                        <th>Timestamp</th>
                    </tr>
                </thead>
                <tbody id="evaluationsBody">
                    <tr><td colspan="3" style="text-align: center;">Loading...</td></tr>
                </tbody>
            </table>
        </div>
    </div>

    <script>
        let scoresChart = null;

        async function fetchData() {
            try {
                const [healthResponse, evaluationsResponse] = await Promise.all([
                    fetch('/api/health'),
                    fetch('/api/evaluations')
                ]);

                const health = await healthResponse.json();
                const evaluations = await evaluationsResponse.json();

                updateSystemStatus(health);
                updateEvaluations(evaluations);
                updateLastUpdate();
            } catch (error) {
                console.error('Error fetching data:', error);
            }
        }

        function updateSystemStatus(health) {
            const statusDiv = document.getElementById('systemStatus');
            const status = health.status === 'healthy' ? 'online' : 'offline';
            statusDiv.innerHTML = `
                <div class="metric">
                    <span class="status ${status}">${health.status.toUpperCase()}</span>
                </div>
            `;
        }

        function updateEvaluations(data) {
            if (data.error) {
                document.getElementById('evaluationStats').innerHTML = `
                    <p style="text-align: center; color: #7f8c8d;">${data.error}</p>
                `;
                return;
            }

            const summary = data.summary || {};
            document.getElementById('evaluationStats').innerHTML = `
                <div class="metric">
                    <div class="metric-value">${summary.total_evaluations || 0}</div>
                    <div class="metric-label">Total Tests</div>
                </div>
            `;

            document.getElementById('performanceMetrics').innerHTML = `
                <div class="metric">
                    <div class="metric-value">${(summary.average_score || 0).toFixed(2)}</div>
                    <div class="metric-label">Average Score</div>
                </div>
            `;

            // Update chart
            if (summary.dimension_averages) {
                updateChart(summary.dimension_averages);
            }

            // Update table
            if (data.evaluations) {
                updateTable(data.evaluations);
            }
        }

        function updateChart(dimensionAverages) {
            const ctx = document.getElementById('scoresChart').getContext('2d');

            if (scoresChart) {
                scoresChart.destroy();
            }

            const labels = Object.keys(dimensionAverages);
            const values = Object.values(dimensionAverages);

            scoresChart = new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: labels,
                    datasets: [{
                        label: 'Average Score',
                        data: values,
                        backgroundColor: 'rgba(52, 152, 219, 0.7)',
                        borderColor: 'rgba(52, 152, 219, 1)',
                        borderWidth: 2
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {
                        y: {
                            beginAtZero: true,
                            max: 1.0
                        }
                    }
                }
            });
        }

        function updateTable(evaluations) {
            const tbody = document.getElementById('evaluationsBody');
            tbody.innerHTML = '';

            evaluations.slice(0, 10).forEach((evaluation, index) => {
                const row = tbody.insertRow();
                row.innerHTML = `
                    <td>Test ${index + 1}</td>
                    <td>
                        <div class="score-bar">
                            <div class="score-fill" style="width: ${evaluation.overall_score * 100}%"></div>
                        </div>
                        ${evaluation.overall_score.toFixed(2)}
                    </td>
                    <td>${new Date(evaluation.timestamp).toLocaleString()}</td>
                `;
            });
        }

        function updateLastUpdate() {
            document.getElementById('lastUpdate').textContent = new Date().toLocaleString();
        }

        function refreshData() {
            fetchData();
        }

        // Initial load
        fetchData();

        // Auto-refresh every 30 seconds
        setInterval(fetchData, 30000);
    </script>
</body>
</html>
        """

    def run(self, debug: bool = False):
        """
        Run the dashboard server.

        Args:
            debug: Enable debug mode
        """
        print(f"🚀 Starting dashboard server on http://localhost:{self.port}")
        print(f"📊 Dashboard available at http://localhost:{self.port}")
        self.app.run(host="0.0.0.0", port=self.port, debug=debug)


if __name__ == "__main__":
    # Example usage
    server = DashboardServer(port=5000)
    server.run(debug=True)
