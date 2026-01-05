# Prometheus Receiver Translation Telemetry Test

This is a minimal setup to test my PR that adds `prometheus_receiver_translation_metric_points_attempted_total` and `prometheus_receiver_translation_metric_points_dropped_total` telemetry metrics to `prometheusreceiver`.

It includes a fake metrics server serves valid metrics (gauges, counters, complete histograms) and intentionally malformed metrics (incomplete histograms missing `_count`). The collector scrapes these and exposes telemetry showing how many data points were attempted vs dropped.

## Step-by-Step

### Prerequisites

- Python 3
- Git checkout [my fork's branch](https://github.com/lucasfcosta/opentelemetry-collector-contrib/tree/feat/add-prometheusreceiver-dropped-metrics)

### Step 1: Start the Fake Metrics Server

```bash
python3 fake_metrics_server.py
```

The [`fake_metrics_server.py`](fake_metrics_server.py) exposes on `localhost:9999/metrics`:
- 2 valid gauges, 2 valid counters, 1 complete histogram (5 successful data points)
- 2 incomplete histograms missing `_count` (2 attempted, 2 dropped)

### Step 2: Build and Start the Collector

```bash
# on the collector's directory
make otelcontribcol
./bin/otelcontribcol_darwin_arm64 --config ~/Repositories/prometheus-receiver-telemetry-test/collector-config.yaml
```

### Step 3: Verify the Telemetry Metrics

Wait a few seconds for the first scrape, then query the collector's telemetry endpoint:

```bash
curl -s http://localhost:8888/metrics | grep prometheus_receiver_translation
```

You should see something like this if you catch the first scrape:

```
otelcol_prometheus_receiver_translation_metric_points_attempted_total{...} 12
otelcol_prometheus_receiver_translation_metric_points_dropped_total{...} 2
```

**Why 12 attempted instead of just the 7 we actually expose?**

Prometheus seems to generate 5 internal scrape metrics per target: `up`, `scrape_duration_seconds`, `scrape_samples_scraped`, `scrape_series_added`, `scrape_samples_post_metric_relabeling`. These are processed through the pipeline (check collector logs for the `debug` exporter output to see them).

Total: 7 (our metrics) + 5 (Prometheus internals) = 12 attempted, 2 dropped

### Step 4: Watch Metrics Increment

```bash
watch -n 3 'curl -s http://localhost:8888/metrics | grep prometheus_receiver_translation.*_total | grep -oE "[0-9]+$"'
```

Every few seconds you should see:
- First number (attempted): increases by 12 (7 from our server + 5 Prometheus builtin metrics)
- Second number (dropped): increases by 2 (our 2 incomplete histograms)

On the `debug` exporter logs, you should see lines for each metric.
