"""
Tests for Prometheus metrics exporter.
"""

import pytest
from prometheus_client import REGISTRY
import time
from unittest.mock import patch, MagicMock


def test_prometheus_client_import():
    """Test that prometheus_client can be imported."""
    from prometheus_client import Counter, Gauge, Histogram
    assert Counter is not None
    assert Gauge is not None
    assert Histogram is not None


def test_metrics_defined():
    """Test that our custom metrics are properly initialized."""
    # Import app to ensure metrics are registered
    import app
    from prometheus_client import Counter, Gauge, Histogram

    # Verify the metrics objects exist on the app module
    assert hasattr(app, 'requests_total')
    assert hasattr(app, 'active_users')
    assert hasattr(app, 'request_duration')

    # Verify they are the correct types
    assert isinstance(app.requests_total, Counter)
    assert isinstance(app.active_users, Gauge)
    assert isinstance(app.request_duration, Histogram)

    # Test that metrics are functional
    # Counter should be incrementable with labels
    app.requests_total.labels(method='GET', endpoint='/test').inc()

    # Gauge should be settable
    app.active_users.set(50)

    # Histogram should accept observations
    app.request_duration.labels(endpoint='/test').observe(0.1)


def test_counter_increment():
    """Test that counter can be incremented."""
    from prometheus_client import Counter

    test_counter = Counter('test_counter', 'A test counter')

    # Get initial value
    initial_value = test_counter._value.get()

    # Increment counter
    test_counter.inc()

    # Verify it increased
    assert test_counter._value.get() == initial_value + 1


def test_gauge_set():
    """Test that gauge can be set to a value."""
    from prometheus_client import Gauge

    test_gauge = Gauge('test_gauge', 'A test gauge')

    # Set gauge value
    test_value = 42.5
    test_gauge.set(test_value)

    # Verify value
    assert test_gauge._value.get() == test_value


def test_histogram_observe():
    """Test that histogram can observe values."""
    from prometheus_client import Histogram

    test_histogram = Histogram('test_histogram', 'A test histogram')

    # Observe some values
    test_histogram.observe(0.5)
    test_histogram.observe(1.0)
    test_histogram.observe(1.5)

    # Get metrics
    samples = list(test_histogram.collect())[0].samples

    # Check that count increased
    count_sample = [s for s in samples if s.name == 'test_histogram_count'][0]
    assert count_sample.value == 3


def test_metrics_have_labels():
    """Test that metrics with labels work correctly."""
    from prometheus_client import Counter

    labeled_counter = Counter(
        'test_labeled_counter',
        'A test counter with labels',
        ['method', 'endpoint']
    )

    # Increment with different labels
    labeled_counter.labels(method='GET', endpoint='/api/test').inc()
    labeled_counter.labels(method='POST', endpoint='/api/test').inc()
    labeled_counter.labels(method='GET', endpoint='/api/test').inc()

    # Collect metrics
    samples = list(labeled_counter.collect())[0].samples

    # Verify we have samples with different labels
    assert len(samples) >= 2


@patch('time.sleep')
def test_simulate_traffic_mock(mock_sleep):
    """Test that simulate_traffic function exists and uses expected components."""
    # This is a basic structural test
    import app

    # Check that the simulate_traffic function exists
    assert hasattr(app, 'simulate_traffic')
    assert callable(app.simulate_traffic)


def test_app_metrics_initialized():
    """Test that app metrics are properly initialized."""
    import app

    # Check that metrics are defined
    assert hasattr(app, 'requests_total')
    assert hasattr(app, 'active_users')
    assert hasattr(app, 'request_duration')
