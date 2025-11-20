# Observability Stack

This document explains the observability components deployed in the `metrics-demo` namespace.

## Components

### 1. Prometheus (Metrics)
- **Purpose**: Scrape and store metrics from the application
- **Service**: `prometheus:9090`
- **Image**: `prom/prometheus:latest`

#### Configuration
Prometheus is configured to:
- Scrape itself on port 9090
- Auto-discover pods in the `metrics-demo` namespace with annotations:
  - `prometheus.io/scrape: "true"`
  - `prometheus.io/port: "8000"`
  - `prometheus.io/path: "/metrics"`

#### Access Prometheus UI
```bash
# Port forward to access the UI
kubectl port-forward -n metrics-demo service/prometheus 9090:9090

# Open browser to http://localhost:9090
```

#### Example Queries
```promql
# Total requests
sum(rate(http_requests_total[5m])) by (endpoint, method)

# Request duration
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))

# Active users
active_users
```

### 2. OpenTelemetry Collector (Traces)
- **Purpose**: Receive, process, and export distributed traces
- **Service**: `otel-collector:4317` (gRPC), `otel-collector:4318` (HTTP)
- **Image**: `otel/opentelemetry-collector:latest`

#### Configuration
The collector is configured with:
- **Receivers**: OTLP over gRPC (4317) and HTTP (4318)
- **Processors**:
  - `batch`: Batches spans for efficiency
  - `memory_limiter`: Prevents OOM
- **Exporters**:
  - `logging`: Prints traces to console (for debugging)

#### Access Collector Logs
```bash
# View traces being received
kubectl logs -n metrics-demo -l app=otel-collector -f
```

### 3. Application
- **Service**: `prometheus-metrics-service:8000`
- **Metrics endpoint**: `/metrics`
- **Trace exporter**: OTLP to `otel-collector:4317`

## Deployment

### Deploy Everything
```bash
# Build the app image
just build

# Deploy the full stack
kubectl apply -k k8s/

# Check status
kubectl get all -n metrics-demo
```

### Verify Components

#### Check Prometheus Targets
```bash
# Port forward Prometheus
kubectl port-forward -n metrics-demo service/prometheus 9090:9090

# Navigate to http://localhost:9090/targets
# You should see the prometheus-metrics-app endpoints
```

#### Check Traces
```bash
# View OTel Collector logs to see traces
kubectl logs -n metrics-demo -l app=otel-collector -f

# You should see span data being exported
```

## Troubleshooting

### Prometheus Not Scraping
1. Check pod annotations:
```bash
kubectl get pods -n metrics-demo -o yaml | grep -A 3 "prometheus.io"
```

2. Check Prometheus logs:
```bash
kubectl logs -n metrics-demo deployment/prometheus
```

3. Verify targets in Prometheus UI:
```
http://localhost:9090/targets
```

### Traces Not Appearing
1. Check app logs for OTLP endpoint:
```bash
kubectl logs -n metrics-demo -l app=prometheus-metrics
```

Should show: `Using OTLP exporter: otel-collector:4317`

2. Check collector is receiving traces:
```bash
kubectl logs -n metrics-demo deployment/otel-collector
```

3. Verify network connectivity:
```bash
kubectl exec -n metrics-demo deployment/prometheus-metrics-app -- \
  nc -zv otel-collector 4317
```

## Extending the Stack

### Add Jaeger for Trace Visualization
1. Deploy Jaeger:
```bash
kubectl apply -f https://raw.githubusercontent.com/jaegertracing/jaeger-operator/main/deploy/crds/jaegertracing.io_jaegers_crd.yaml
```

2. Update `otel-collector-config.yaml` to export to Jaeger:
```yaml
exporters:
  jaeger:
    endpoint: jaeger-collector:14250
    tls:
      insecure: true

service:
  pipelines:
    traces:
      exporters: [logging, jaeger]
```

### Add Grafana for Dashboards
1. Deploy Grafana
2. Add Prometheus as a data source
3. Import dashboards for application metrics

## RBAC

Prometheus requires cluster-level permissions to discover pods:
- ServiceAccount: `prometheus`
- ClusterRole: Can read pods, services, endpoints
- ClusterRoleBinding: Binds the role to the service account

## Resource Limits

| Component | Memory Request | Memory Limit | CPU Request | CPU Limit |
|-----------|---------------|--------------|-------------|-----------|
| App | 64Mi | 128Mi | 100m | 200m |
| Prometheus | 256Mi | 512Mi | 100m | 500m |
| OTel Collector | 128Mi | 512Mi | 100m | 500m |

## Data Retention

- **Prometheus**: Uses `emptyDir` volume (data lost on pod restart). For production, use a PersistentVolume.
- **OTel Collector**: No storage, forwards traces immediately.
