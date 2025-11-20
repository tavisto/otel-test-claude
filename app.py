#!/usr/bin/env python3
"""
Simple Prometheus metrics and OpenTelemetry tracing example.

This script demonstrates:
- Prometheus metrics: Counter, Gauge, Histogram
- OpenTelemetry distributed tracing
"""

import os
import time
import random
from prometheus_client import Counter, Gauge, Histogram, start_http_server
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    BatchSpanProcessor,
    ConsoleSpanExporter,
)
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource

# Initialize OpenTelemetry tracing
resource = Resource.create({"service.name": "prometheus-metrics-app"})
trace.set_tracer_provider(TracerProvider(resource=resource))
tracer = trace.get_tracer(__name__)

# Configure span exporter based on environment
# Use OTLP exporter if collector endpoint is configured, otherwise console
otel_collector_endpoint = os.getenv('OTEL_EXPORTER_OTLP_ENDPOINT', '')

if otel_collector_endpoint:
    print(f"Using OTLP exporter: {otel_collector_endpoint}")
    span_exporter = OTLPSpanExporter(endpoint=otel_collector_endpoint, insecure=True)
else:
    print("Using Console exporter (no OTEL_EXPORTER_OTLP_ENDPOINT set)")
    span_exporter = ConsoleSpanExporter()

span_processor = BatchSpanProcessor(span_exporter)
trace.get_tracer_provider().add_span_processor(span_processor)

# Define metrics
requests_total = Counter(
    'http_requests_total',
    'Total number of HTTP requests',
    ['method', 'endpoint']
)

active_users = Gauge(
    'active_users',
    'Number of currently active users'
)

request_duration = Histogram(
    'http_request_duration_seconds',
    'HTTP request latency in seconds',
    ['endpoint']
)


def process_request(endpoint, method):
    """Process a single request with tracing."""
    with tracer.start_as_current_span("process_request") as span:
        # Add attributes to the span
        span.set_attribute("http.method", method)
        span.set_attribute("http.endpoint", endpoint)

        # Simulate request processing
        duration = random.uniform(0.01, 0.5)

        # Create a child span for database operation
        with tracer.start_as_current_span("database_query") as db_span:
            db_span.set_attribute("db.operation", "SELECT")
            time.sleep(duration * 0.3)  # Simulate DB query time

        # Create a child span for business logic
        with tracer.start_as_current_span("business_logic") as logic_span:
            logic_span.set_attribute("user.count", random.randint(10, 100))
            time.sleep(duration * 0.7)  # Simulate processing time

        # Record metrics
        requests_total.labels(method=method, endpoint=endpoint).inc()
        request_duration.labels(endpoint=endpoint).observe(duration)

        span.set_attribute("http.status_code", 200)

        return duration


def simulate_traffic():
    """Simulate some application traffic to generate metrics and traces."""
    endpoints = ['/api/users', '/api/products', '/api/orders']
    methods = ['GET', 'POST']

    while True:
        # Simulate HTTP requests with tracing
        endpoint = random.choice(endpoints)
        method = random.choice(methods)

        process_request(endpoint, method)

        # Simulate active users fluctuation
        active_users.set(random.randint(10, 100))

        # Wait before next iteration
        time.sleep(1)


if __name__ == '__main__':
    # Start the Prometheus metrics server on port 8000
    print("Starting Prometheus metrics server on port 8000...")
    print("Metrics available at: http://localhost:8000/metrics")
    print("OpenTelemetry tracing enabled (console exporter)")
    start_http_server(8000)

    # Start simulating traffic
    print("Simulating traffic with traces... (Press Ctrl+C to stop)")
    try:
        simulate_traffic()
    except KeyboardInterrupt:
        print("\nShutting down...")
        # Flush remaining spans
        trace.get_tracer_provider().shutdown()
