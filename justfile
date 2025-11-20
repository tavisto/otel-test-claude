# Justfile for Prometheus Metrics Example

# Default recipe - show available commands
default:
    @just --list

# Build the Docker image
build:
    docker-compose build

# Run the application in Docker
run:
    docker-compose up

# Run the application in detached mode
run-detached:
    docker-compose up -d

# Stop running containers
stop:
    docker-compose down

# Build and run the application
build-run: build run

# Run tests in Docker
test:
    docker-compose run --rm prometheus-app python -m pytest tests/ -v

# Run tests locally (requires local virtualenv)
test-local:
    python -m pytest tests/ -v

# View logs from running container
logs:
    docker-compose logs -f prometheus-app

# Check if metrics endpoint is responding
check-metrics:
    @echo "Checking metrics endpoint..."
    @curl -s http://localhost:8000/metrics | head -n 20

# Clean up Docker resources
clean:
    docker-compose down -v
    docker system prune -f

# Rebuild from scratch (no cache)
rebuild:
    docker-compose build --no-cache

# Run shell in the container
shell:
    docker-compose run --rm prometheus-app /bin/bash

# Format Python code with black (if available locally)
format:
    python -m black app.py tests/

# Lint Python code with flake8 (if available locally)
lint:
    python -m flake8 app.py tests/ --max-line-length=100

# Kubernetes deployment commands

# Deploy to Kubernetes using kustomize
k8s-deploy:
    kubectl apply -k k8s/

# Delete from Kubernetes
k8s-delete:
    kubectl delete -k k8s/

# Check deployment status
k8s-status:
    kubectl get all -n metrics-demo

# View pod logs
k8s-logs:
    kubectl logs -n metrics-demo -l app=prometheus-metrics --tail=100 -f

# Port forward to access metrics locally
k8s-port-forward:
    kubectl port-forward -n metrics-demo service/prometheus-metrics-service 8000:8000

# Execute shell in a pod
k8s-shell:
    kubectl exec -it -n metrics-demo deployment/prometheus-metrics-app -- /bin/bash

# Check metrics endpoint via port-forward (run k8s-port-forward first)
k8s-check-metrics:
    @echo "Checking metrics endpoint (ensure port-forward is running)..."
    @curl -s http://localhost:8000/metrics | head -n 20

# Restart deployment
k8s-restart:
    kubectl rollout restart -n metrics-demo deployment/prometheus-metrics-app

# View deployment describe
k8s-describe:
    kubectl describe deployment -n metrics-demo prometheus-metrics-app

# Full build and deploy to k8s
k8s-build-deploy: build k8s-deploy

# Kill all port-forward processes
k8s-kill-port-forwards:
    @echo "Killing all kubectl port-forward processes..."
    @pkill -f "kubectl port-forward" || echo "No port-forward processes found"

# Clean up everything - delete k8s resources and kill port-forwards
k8s-cleanup: k8s-kill-port-forwards k8s-delete
    @echo "Kubernetes cleanup complete!"

# Port forward Prometheus
k8s-port-forward-prometheus:
    kubectl port-forward -n metrics-demo service/prometheus 9090:9090

# Port forward Jaeger
k8s-port-forward-jaeger:
    kubectl port-forward -n metrics-demo service/jaeger 16686:16686

# Port forward Grafana
k8s-port-forward-grafana:
    kubectl port-forward -n metrics-demo service/grafana 3000:3000

# Port forward all observability services (run in separate terminals)
k8s-port-forward-all:
    @echo "Starting all port forwards in background..."
    @echo "Prometheus: http://localhost:9090"
    @echo "Jaeger: http://localhost:16686"
    @echo "Grafana: http://localhost:3000"
    @echo ""
    @echo "Starting port forwards (use 'just k8s-kill-port-forwards' to stop)..."
    kubectl port-forward -n metrics-demo service/prometheus 9090:9090 & \
    kubectl port-forward -n metrics-demo service/jaeger 16686:16686 & \
    kubectl port-forward -n metrics-demo service/grafana 3000:3000 &
    @echo "Port forwards started in background"
