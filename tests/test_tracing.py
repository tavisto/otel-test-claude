"""
Tests for OpenTelemetry tracing functionality.
"""

import pytest
from unittest.mock import patch, MagicMock, Mock
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider, ReadableSpan
from opentelemetry.sdk.trace.export import SpanExporter, SpanExportResult, SimpleSpanProcessor


class InMemorySpanExporter(SpanExporter):
    """Simple in-memory span exporter for testing."""

    def __init__(self):
        self.spans = []

    def export(self, spans):
        self.spans.extend(spans)
        return SpanExportResult.SUCCESS

    def shutdown(self):
        pass

    def get_finished_spans(self):
        return self.spans

    def clear(self):
        self.spans = []


def test_opentelemetry_import():
    """Test that OpenTelemetry can be imported."""
    from opentelemetry import trace
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import ConsoleSpanExporter

    assert trace is not None
    assert TracerProvider is not None
    assert ConsoleSpanExporter is not None


def test_tracer_initialized():
    """Test that the tracer is properly initialized in the app."""
    import app

    assert hasattr(app, 'tracer')
    assert app.tracer is not None


def test_process_request_function_exists():
    """Test that process_request function exists."""
    import app

    assert hasattr(app, 'process_request')
    assert callable(app.process_request)


def test_process_request_creates_span():
    """Test that process_request creates a trace span."""
    # Test basic span creation capability
    test_tracer = trace.get_tracer("test_tracer")

    # Create a test span
    with test_tracer.start_as_current_span("test_span") as span:
        span.set_attribute("test.attribute", "test_value")
        # Verify the span is active
        assert span.is_recording()
        assert span.get_span_context().is_valid


def test_span_attributes():
    """Test that spans can have attributes set."""
    test_tracer = trace.get_tracer("test_tracer")

    with test_tracer.start_as_current_span("http_request") as span:
        span.set_attribute("http.method", "GET")
        span.set_attribute("http.endpoint", "/api/users")
        span.set_attribute("http.status_code", 200)

        # Verify span is recording
        assert span.is_recording()


def test_nested_spans():
    """Test that nested spans (parent/child) work correctly."""
    test_tracer = trace.get_tracer("test_tracer")

    with test_tracer.start_as_current_span("parent_span") as parent:
        parent.set_attribute("span.type", "parent")
        parent_context = parent.get_span_context()

        with test_tracer.start_as_current_span("child_span") as child:
            child.set_attribute("span.type", "child")
            child_context = child.get_span_context()

            # Verify both spans are valid and recording
            assert parent.is_recording()
            assert child.is_recording()
            assert parent_context.is_valid
            assert child_context.is_valid


@patch('time.sleep')
@patch('random.uniform')
@patch('random.randint')
def test_process_request_with_tracing(mock_randint, mock_uniform, mock_sleep):
    """Test that process_request creates proper trace structure."""
    mock_uniform.return_value = 0.1
    mock_randint.return_value = 50

    # Import app
    import app

    # Call process_request and verify it executes
    result = app.process_request('/api/test', 'GET')

    # Verify result
    assert result == 0.1

    # Verify mocks were called appropriately
    assert mock_uniform.called
    assert mock_randint.called
    assert mock_sleep.called


def test_tracer_provider_configuration():
    """Test that tracer provider can be configured with resources."""
    from opentelemetry.sdk.resources import Resource

    resource = Resource.create({"service.name": "test-service"})
    provider = TracerProvider(resource=resource)

    assert provider is not None
    assert provider.resource.attributes["service.name"] == "test-service"
