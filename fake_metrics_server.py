#!/usr/bin/env python3
"""
Fake Prometheus metrics server for testing the prometheus receiver's
translation telemetry metrics.

Serves both valid and intentionally malformed metrics to test:
- otelcol_prometheus_receiver_translation_metric_points_attempted
- otelcol_prometheus_receiver_translation_metric_points_dropped
"""

from http.server import HTTPServer, BaseHTTPRequestHandler

METRICS = """# HELP valid_gauge A valid gauge metric
# TYPE valid_gauge gauge
valid_gauge{env="prod"} 42
valid_gauge{env="dev"} 10

# HELP valid_counter A valid counter metric
# TYPE valid_counter counter
valid_counter_total{method="GET"} 100
valid_counter_total{method="POST"} 50

# HELP complete_histogram A complete histogram (should succeed)
# TYPE complete_histogram histogram
complete_histogram_bucket{le="10"} 5
complete_histogram_bucket{le="50"} 15
complete_histogram_bucket{le="100"} 20
complete_histogram_bucket{le="+Inf"} 25
complete_histogram_sum 1500
complete_histogram_count 25

# HELP incomplete_histogram An incomplete histogram missing _count (should be dropped)
# TYPE incomplete_histogram histogram
incomplete_histogram_bucket{le="10"} 3
incomplete_histogram_bucket{le="50"} 8
incomplete_histogram_bucket{le="+Inf"} 12
incomplete_histogram_sum 500
# NOTE: intentionally missing incomplete_histogram_count!

# HELP another_incomplete_histogram Another incomplete histogram (should be dropped)
# TYPE another_incomplete_histogram histogram
another_incomplete_histogram_bucket{region="us",le="5"} 2
another_incomplete_histogram_bucket{region="us",le="+Inf"} 5
# NOTE: missing both _sum and _count!
"""


class MetricsHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/metrics":
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(METRICS.encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        print(f"[metrics-server] {args[0]}")


if __name__ == "__main__":
    port = 9999
    server = HTTPServer(("0.0.0.0", port), MetricsHandler)
    print(f"Fake metrics server running on http://localhost:{port}/metrics")
    server.serve_forever()

