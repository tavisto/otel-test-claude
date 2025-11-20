# Prometheus Metrics and OpenTelemetry Tracing Example

A Python project demonstrating observability with Prometheus metrics and OpenTelemetry distributed tracing.

## Overview

This project demonstrates modern observability practices using:

### Prometheus Metrics
- **Counter**: Total HTTP requests by method and endpoint
- **Gauge**: Number of active users
- **Histogram**: HTTP request duration

### OpenTelemetry Tracing
- **Distributed tracing** with parent and child spans
- **Span attributes** for request metadata
- **Nested spans** for database and business logic operations
- **Console exporter** for viewing trace data

## Quick Start with Just

This project includes a [Justfile](https://github.com/casey/just) for convenient task running.

```bash
# Build the Docker image
just build

# Run the application
just run

# Run tests
just test

# See all available commands
just --list
```

## Setup

### Option 1: Using Docker (Recommended)

The application runs in a Docker container with an isolated Python virtual environment.

1. Build and run with Docker Compose:
```bash
docker-compose up --build
```

Or using Docker directly:
```bash
docker build -t prometheus-metrics .
docker run -p 8000:8000 prometheus-metrics
```

2. Stop the container:
```bash
docker-compose down
```

### Option 2: Local Setup

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python app.py
```

## Usage

Once the application is running:

### Prometheus Metrics
Metrics are exposed at:
```
http://localhost:8000/metrics
```

You can view the metrics in your browser or use curl:
```bash
curl http://localhost:8000/metrics
```

### OpenTelemetry Traces
Trace spans are printed to the console (stdout) in JSON format. Each request generates three spans:
- `process_request` - The main HTTP request span
- `database_query` - Simulated database operation
- `business_logic` - Simulated business processing

Example trace output:
```json
{
  "name": "process_request",
  "attributes": {
    "http.method": "GET",
    "http.endpoint": "/api/users",
    "http.status_code": 200
  }
}
```

## Example Metrics Output

```
# HELP http_requests_total Total number of HTTP requests
# TYPE http_requests_total counter
http_requests_total{endpoint="/api/users",method="GET"} 42.0
http_requests_total{endpoint="/api/products",method="POST"} 18.0

# HELP active_users Number of currently active users
# TYPE active_users gauge
active_users 57.0

# HELP http_request_duration_seconds HTTP request latency in seconds
# TYPE http_request_duration_seconds histogram
http_request_duration_seconds_bucket{endpoint="/api/users",le="0.005"} 3.0
http_request_duration_seconds_bucket{endpoint="/api/users",le="0.01"} 8.0
```

## Docker Details

The Dockerfile creates a Python virtual environment at `/opt/venv` inside the container to isolate dependencies. This ensures:
- Clean separation from system Python packages
- Reproducible builds
- Best practice dependency management

## Integrating with Prometheus

To scrape these metrics with Prometheus, add this job to your `prometheus.yml`:

```yaml
scrape_configs:
  - job_name: 'python-app'
    static_configs:
      - targets: ['localhost:8000']
      # If running Prometheus in Docker, use the container name:
      # - targets: ['prometheus-metrics-exporter:8000']
```

## Observability Features Explained

### Metrics
- `http_requests_total`: Counts total requests, labeled by HTTP method and endpoint
- `active_users`: Current snapshot of active users (simulated)
- `http_request_duration_seconds`: Histogram of request latencies

### Traces
The application creates distributed traces for each simulated request:
- Parent span (`process_request`) tracks the entire request lifecycle
- Child spans (`database_query`, `business_logic`) show operation breakdown
- Span attributes capture request metadata (method, endpoint, status code)
- Trace context enables correlation across distributed systems

The application automatically simulates traffic to generate both metrics and traces.

## Testing

The project includes comprehensive tests for both metrics and tracing:

```bash
just test
```

Test coverage includes:
- Prometheus metric types (Counter, Gauge, Histogram)
- OpenTelemetry span creation and attributes
- Nested span relationships
- Integration with the application logic

## Kubernetes Deployment

### Prerequisites
- Kubernetes cluster (minikube, kind, k3s, or cloud provider)
- kubectl configured
- Docker image built locally

### Quick Start

1. Build the Docker image:
```bash
just build
```

2. Load image into your cluster (for local clusters):
```bash
# For minikube
minikube image load prometheus-metrics:latest

# For kind
kind load docker-image prometheus-metrics:latest

# For k3s/Rancher Desktop - image is already available
```

3. Deploy to Kubernetes:
```bash
just k8s-deploy
```

4. Check deployment status:
```bash
just k8s-status
```

5. Access metrics via port-forward:
```bash
just k8s-port-forward
# In another terminal:
curl http://localhost:8000/metrics
```

### Kubernetes Resources

The deployment creates:
- **Namespace**: `metrics-demo`
- **Application**:
  - Deployment: `prometheus-metrics-app` (2 replicas)
  - Service: `prometheus-metrics-service` (ClusterIP on port 8000)
- **Prometheus** (Metrics):
  - Deployment: `prometheus` (1 replica)
  - Service: `prometheus` (ClusterIP on port 9090)
  - ConfigMap: `prometheus-config`
  - RBAC: ServiceAccount, ClusterRole, ClusterRoleBinding
- **OpenTelemetry Collector** (Traces):
  - Deployment: `otel-collector` (1 replica)
  - Service: `otel-collector` (ClusterIP on ports 4317/4318)
  - ConfigMap: `otel-collector-config`

### Observability Stack

The full observability stack includes:

#### Prometheus (Metrics Collection)
- Auto-discovers pods with annotations
- Scrapes metrics every 15 seconds
- Access UI: `kubectl port-forward -n metrics-demo service/prometheus 9090:9090`

#### OpenTelemetry Collector (Trace Collection)
- Receives traces via OTLP (gRPC on 4317, HTTP on 4318)
- Batches and processes spans
- Exports to logging (console) for debugging
- View traces: `kubectl logs -n metrics-demo -l app=otel-collector -f`

#### Application Integration
The application automatically:
- Exposes Prometheus metrics at `/metrics`
- Sends traces to OTel Collector via OTLP
- Uses environment variable `OTEL_EXPORTER_OTLP_ENDPOINT`

See [k8s/OBSERVABILITY.md](k8s/OBSERVABILITY.md) for detailed documentation.

## Available Just Commands

### Docker Commands

| Command | Description |
|---------|-------------|
| `just build` | Build the Docker image |
| `just run` | Run the application in Docker |
| `just run-detached` | Run in background (detached mode) |
| `just stop` | Stop running containers |
| `just build-run` | Build and run in one command |
| `just test` | Run tests in Docker |
| `just test-local` | Run tests locally (requires virtualenv) |
| `just logs` | View container logs |
| `just check-metrics` | Check if metrics endpoint is responding |
| `just clean` | Clean up Docker resources |
| `just rebuild` | Rebuild without cache |
| `just shell` | Open shell in container |

### Kubernetes Commands

| Command | Description |
|---------|-------------|
| `just k8s-deploy` | Deploy to Kubernetes |
| `just k8s-delete` | Delete from Kubernetes |
| `just k8s-status` | Check deployment status |
| `just k8s-logs` | View pod logs (follow mode) |
| `just k8s-port-forward` | Port forward to access metrics locally |
| `just k8s-shell` | Open shell in a pod |
| `just k8s-check-metrics` | Check metrics via port-forward |
| `just k8s-restart` | Restart deployment |
| `just k8s-describe` | View deployment details |
| `just k8s-build-deploy` | Build and deploy in one command |
| `just --list` | Show all available commands |
