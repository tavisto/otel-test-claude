# Project Context: Prometheus Metrics & OpenTelemetry Tracing Demo

**Created**: 2025-11-03
**Status**: Complete and functional

## Project Summary

Built a complete observability stack demonstrating Prometheus metrics and OpenTelemetry distributed tracing in Kubernetes. The project includes a Python application, metrics collection, trace collection and storage, and a unified Grafana dashboard.

## Technology Stack

- **Language**: Python 3.12
- **Containerization**: Docker with virtualenv
- **Orchestration**: Kubernetes (tested with Colima)
- **Build Tool**: Just (justfile)
- **Testing**: pytest
- **Metrics**: Prometheus + prometheus_client
- **Tracing**: OpenTelemetry (OTLP) + Jaeger
- **Visualization**: Grafana
- **Infrastructure**: Kustomize

## Architecture

```
App (2 replicas) → Prometheus (metrics)
                 ↓
              OTel Collector → Jaeger (traces)
                 ↓
              Grafana (unified dashboard)
```

## Project Structure

```
.
├── app.py                          # Main application with metrics & tracing
├── requirements.txt                # Python dependencies
├── Dockerfile                      # Container with virtualenv
├── docker-compose.yml              # Local development
├── justfile                        # Build automation
├── tests/
│   ├── test_metrics.py            # Prometheus metrics tests (8 tests)
│   └── test_tracing.py            # OpenTelemetry tracing tests (8 tests)
├── k8s/
│   ├── namespace.yaml             # metrics-demo namespace
│   ├── deployment.yaml            # App deployment (2 replicas)
│   ├── service.yaml               # App service
│   ├── prometheus-config.yaml     # Scrape configuration
│   ├── prometheus.yaml            # Prometheus deployment + RBAC
│   ├── otel-collector-config.yaml # Pipeline configuration
│   ├── otel-collector.yaml        # OTel Collector deployment
│   ├── jaeger.yaml                # Jaeger all-in-one
│   ├── grafana-datasources.yaml   # Prometheus & Jaeger datasources
│   ├── grafana-dashboards-config.yaml  # Dashboard provisioning
│   ├── grafana-dashboard.yaml     # Dashboard JSON
│   ├── grafana.yaml               # Grafana deployment
│   └── kustomization.yaml         # Kustomize configuration
├── CLAUDE.md                       # Development guide & debugging techniques
├── PROJECT_CONTEXT.md              # This file
└── README.md                       # User documentation

```

## Key Features Implemented

### 1. Application (app.py)
- **Metrics Endpoint**: HTTP server on port 8000 serving `/metrics`
- **Prometheus Metrics**:
  - `http_requests_total` (Counter) - tracks requests by method/endpoint/status
  - `active_users` (Gauge) - simulates active user count
  - `http_request_duration_seconds` (Histogram) - request latency distribution
- **OpenTelemetry Traces**:
  - Parent span: `process_request` (200-500ms)
  - Child span: `database_query` (100-200ms)
  - Child span: `business_logic` (200-400ms)
  - Includes HTTP attributes (method, endpoint, status_code)
- **Environment-based OTLP Endpoint**: Uses `OTEL_EXPORTER_OTLP_ENDPOINT` or falls back to console

### 2. Kubernetes Deployment
- **Namespace**: `metrics-demo`
- **App Replicas**: 2 pods for load distribution
- **Resource Limits**: Set on all deployments
- **Prometheus Annotations**: Auto-discovery via `prometheus.io/scrape`
- **RBAC**: ClusterRole for Prometheus to discover pods
- **Services**: ClusterIP for all components

### 3. Observability Stack
- **Prometheus**:
  - Kubernetes service discovery
  - 15s scrape interval
  - Scrapes both app pods
- **OpenTelemetry Collector**:
  - OTLP receivers (gRPC :4317, HTTP :4318)
  - Batch processor for efficiency
  - Memory limiter (512MB limit, 128MB spike)
  - Debug exporter (replaced deprecated logging exporter)
  - OTLP exporter to Jaeger
- **Jaeger**:
  - All-in-one deployment
  - OTLP ingestion enabled
  - UI on port 16686
- **Grafana**:
  - Anonymous auth enabled (Admin role)
  - Auto-provisioned datasources (Prometheus + Jaeger)
  - Auto-provisioned dashboard with 11 panels

### 4. Grafana Dashboard
- **Metrics Overview Section**:
  - Request Rate by Endpoint (timeseries)
  - Active Users (stat with thresholds)
  - Total Requests (stat)
  - Request Rate Total (stat with sparkline)
  - Request Duration p95/p50 (timeseries)
  - Request Distribution by Endpoint (pie chart)
- **Distributed Traces Section**:
  - Recent Traces panel (traces type with Jaeger query)
- **Metrics to Traces Correlation Section**:
  - Request Rate with Trace Links (timeseries with drill-down)

## Development Commands

```bash
# Docker Development
just build          # Build Docker image
just run            # Run container locally
just test           # Run pytest in container (16 tests pass)

# Kubernetes Deployment
just k8s-deploy     # kubectl apply -k k8s/
just k8s-delete     # kubectl delete -k k8s/
just k8s-status     # Check pod status
just k8s-logs       # Stream app logs
just k8s-port-forward-all  # Forward Prometheus, Jaeger, Grafana

# Manual Port Forwards
kubectl port-forward -n metrics-demo service/prometheus 9090:9090
kubectl port-forward -n metrics-demo service/jaeger 16686:16686
kubectl port-forward -n metrics-demo service/grafana 3000:3000
```

## Issues Encountered & Resolved

### 1. Image Name Mismatch (ErrImageNeverPull)
- **Problem**: Deployment referenced `prometheus-metrics:latest` but Docker image was `claude-test-prometheus-app:latest`
- **Solution**: Updated `deployment.yaml` and `kustomization.yaml` image references
- **Detection**: `kubectl describe deployment` showed ImagePullBackOff

### 2. OTel Collector CrashLoopBackOff
- **Problem**: Collector crashed with "logging exporter has been deprecated"
- **Solution**: Changed `exporters.logging` to `exporters.debug` in `otel-collector-config.yaml`
- **Detection**: `kubectl logs` on OTel Collector pod showed deprecation error

### 3. Dashboard Provisioning Failed
- **Problem**: "Dashboard title cannot be empty" error
- **Root Cause**: Dashboard JSON wrapped in `{"dashboard": {...}}` structure
- **Solution**: Removed wrapper, used bare JSON with title at root level
- **Detection**: Grafana logs showed provisioning error

### 4. Traces Panel 400 Bad Request
- **Problem**: Traces panel couldn't query Jaeger
- **Analysis**:
  - Verified Jaeger had traces (✓)
  - Verified datasource UID matched (✓)
  - Checked query format (query vs service field)
- **Solution**: Panel configuration corrected to use `query: "prometheus-metrics-app"`
- **Note**: Panel uses `queryType: "search"` with service name in `query` field

## Verification Steps Performed

### Metrics Verification
```bash
# Check Prometheus targets
curl http://localhost:9090/api/v1/targets | jq '.data.activeTargets[] | {job, health, lastError}'

# Query metrics
curl http://localhost:9090/api/v1/query?query=http_requests_total | jq '.data.result | length'
# Result: 12+ time series (2 pods × multiple endpoints/methods/statuses)

# List all metrics
curl http://localhost:9090/api/v1/label/__name__/values | jq '.data[]'
```

### Traces Verification
```bash
# Check services
curl http://localhost:16686/api/services | jq '.data'
# Result: ["prometheus-metrics-app", "jaeger-all-in-one"]

# Query traces
curl http://localhost:16686/api/traces?service=prometheus-metrics-app&limit=5 | jq '.data | length'
# Result: 5 traces found

# Inspect trace structure
curl http://localhost:16686/api/traces?service=prometheus-metrics-app&limit=1 | jq '.data[0].spans[] | .operationName'
# Result: process_request, database_query, business_logic
```

### Grafana Verification
```bash
# Check datasources
curl http://localhost:3000/api/datasources | jq '.[] | {name, type, uid}'

# Test Prometheus datasource
curl http://localhost:3000/api/datasources/proxy/1/api/v1/query?query=up | jq 'has("data")'
# Result: true

# Test Jaeger datasource
curl http://localhost:3000/api/datasources/proxy/2/api/services | jq '.data | length'
# Result: 2 services

# List dashboards
curl http://localhost:3000/api/search?type=dash-db | jq '.[] | {title, uid}'
# Result: {"title": "Prometheus Metrics & Traces", "uid": "..."}
```

## Debugging Techniques Used

### Kubernetes Debugging
1. **Pod Status**: `kubectl get pods -n metrics-demo`
2. **Pod Logs**: `kubectl logs -n metrics-demo <pod> --tail=50`
3. **Pod Events**: `kubectl describe pod -n metrics-demo <pod>`
4. **Deployment Status**: `kubectl rollout status deployment/<name> -n metrics-demo`
5. **Label Selectors**: `kubectl logs -n metrics-demo -l app=grafana -f`

### API Debugging
1. **Pretty Print JSON**: `curl -s <URL> | python3 -m json.tool`
2. **Extract Fields**: `curl -s <URL> | python3 -c "import sys, json; print(json.load(sys.stdin)['field'])"`
3. **Filter & Count**: `curl -s <URL> | python3 -c "import sys, json; print(len(json.load(sys.stdin)['data']))"`
4. **Complex Queries**: Multi-line Python scripts for nested JSON extraction

### Configuration Debugging
1. **ConfigMap Inspection**: `kubectl get configmap <name> -n metrics-demo -o jsonpath='{.data.file\.json}'`
2. **Live Config Check**: Curl Grafana API to see loaded dashboard vs ConfigMap
3. **Diff Detection**: Compare expected vs actual configuration

### Port Forward Management
1. **Background Jobs**: `kubectl port-forward ... &`
2. **List Jobs**: `jobs`
3. **Kill Jobs**: `kill %1` or `pkill -f "port-forward"`
4. **Restart on Disconnect**: Re-run port-forward command

## Test Coverage

### Unit Tests (16 total, all passing)
**test_metrics.py** (8 tests):
- Counter increment and labels
- Gauge set and labels
- Histogram observe and buckets
- Metric registration

**test_tracing.py** (8 tests):
- Tracer configuration
- Span creation and recording
- Span attributes
- Nested span relationships
- Custom InMemorySpanExporter for testing

## Performance Metrics

- **Prometheus Scrape Interval**: 15s
- **Dashboard Refresh**: 10s (configurable)
- **Trace Sampling**: 100% (demo mode, reduce for production)
- **OTel Batch Size**: Default (configurable in processor)
- **Resource Limits**:
  - Grafana: 256Mi memory, 500m CPU
  - Prometheus: 512Mi memory, 1 CPU
  - OTel Collector: 512Mi memory, 1 CPU

## Access Points

Once deployed with port-forwards:
- **Prometheus**: http://localhost:9090
- **Jaeger UI**: http://localhost:16686
- **Grafana**: http://localhost:3000
  - Login: Anonymous (auto-login as Admin)
  - Dashboard: "Prometheus Metrics & Traces"

## Key Configuration Values

### Datasource UIDs (auto-generated, may vary)
- Prometheus: `PBFA97CFB590B2093`
- Jaeger: `PC9A941E8F2E49454`

### Service Names
- App Service: `prometheus-metrics-app`
- Prometheus Service: `prometheus`
- OTel Collector Service: `otel-collector`
- Jaeger Service: `jaeger`
- Grafana Service: `grafana`

### Ports
- App: 8000 (metrics HTTP)
- Prometheus: 9090 (UI/API)
- OTel Collector: 4317 (OTLP gRPC), 4318 (OTLP HTTP)
- Jaeger: 16686 (UI), 4317 (OTLP gRPC), 14268 (HTTP)
- Grafana: 3000 (UI/API)

## Future Enhancements

Documented in CLAUDE.md:
- Loki for log aggregation (datasource config already present, commented out)
- Exemplars linking metrics to specific traces
- Prometheus alert rules
- Recording rules for pre-computed metrics
- Trace sampling configuration for production
- Persistent volumes for Prometheus and Jaeger data
- High-availability configurations
- Custom Grafana plugins for enhanced visualization

## Documentation Files

1. **CLAUDE.md**: Complete debugging guide with all techniques and commands
2. **README.md**: User-facing documentation (if created)
3. **PROJECT_CONTEXT.md**: This file - comprehensive project summary

## Session Timeline

1. Created Python app with Prometheus metrics
2. Added Docker + virtualenv setup
3. Added Justfile for build/run/test automation
4. Added OpenTelemetry tracing with nested spans
5. Created Kubernetes manifests for app deployment
6. Fixed image name mismatch issue
7. Added Prometheus with RBAC and service discovery
8. Added OpenTelemetry Collector
9. Fixed OTel Collector deprecated exporter
10. Added Jaeger for trace storage
11. Verified complete observability pipeline
12. Added Grafana with datasource provisioning
13. Fixed dashboard JSON structure issue
14. Created comprehensive dashboard with 11 panels
15. Fixed traces panel configuration
16. Documented all techniques in CLAUDE.md
17. Created this context summary

## Lessons Learned

1. **Image Naming**: Keep Docker image name consistent with Kubernetes deployment references
2. **Deprecated APIs**: Check logs immediately for deprecation warnings (OTel logging → debug)
3. **Dashboard Format**: Grafana provisioned dashboards need bare JSON, not wrapped
4. **UID Management**: Datasource UIDs are auto-generated; reference by name or use fixed UIDs
5. **Panel Queries**: Traces panel uses `query` field, not `service` field for Jaeger
6. **Port Forwards**: Background port-forwards can disconnect; always check and restart
7. **API Debugging**: Python one-liners with json module are invaluable for debugging
8. **ConfigMap Updates**: Require pod restart to take effect (rollout restart)
9. **Service Discovery**: Prometheus Kubernetes SD requires RBAC permissions
10. **Testing**: Unit tests for metrics/traces catch issues before deployment

## Next Steps (if continuing)

1. Add persistent volumes for Prometheus and Jaeger
2. Implement alert rules for critical metrics
3. Add Loki for log aggregation
4. Set up exemplars to link metrics to traces
5. Configure trace sampling for production
6. Add more complex trace scenarios (errors, external calls)
7. Create additional dashboards for specific use cases
8. Add Grafana alerting rules
9. Implement custom metrics for business KPIs
10. Set up CI/CD pipeline for automated testing and deployment

## Quick Start (for future reference)

```bash
# Build and test
just build
just test

# Deploy to Kubernetes
just k8s-deploy

# Wait for pods
kubectl wait --for=condition=ready pod -l project=prometheus-metrics-demo -n metrics-demo --timeout=60s

# Port forward all services
just k8s-port-forward-all

# Access UIs
open http://localhost:9090   # Prometheus
open http://localhost:16686  # Jaeger
open http://localhost:3000   # Grafana (dashboard auto-loads)

# Cleanup
just k8s-delete
```

## Troubleshooting Quick Reference

See CLAUDE.md section "Common Issues and Solutions" for detailed troubleshooting steps.

**Most Common Issues**:
1. Port forwards disconnecting → Re-run port-forward commands
2. Dashboard not loading → Check Grafana logs, verify ConfigMap
3. No traces showing → Verify OTel Collector logs, check Jaeger API
4. Metrics not appearing → Check Prometheus targets, verify pod annotations
5. Pods not starting → Check logs, describe pod for events

---

**End of Project Context**
