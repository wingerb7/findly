import logging
import time
from typing import Any, Dict

from prometheus_client import (
    CONTENT_TYPE_LATEST,
    REGISTRY,
    Counter,
    Gauge,
    Histogram,
    generate_latest,
)

logger = logging.getLogger(__name__)

# Global flag to prevent duplicate registration
_metrics_initialized = False


def _get_or_create_metric(metric_type, name, description, **kwargs):
    """Get existing metric or create new one to prevent duplicates."""

    try:
        # Try to get existing metric from registry
        existing_metric = REGISTRY._names_to_collectors.get(name)
        if existing_metric:
            return existing_metric
    except Exception:
        pass

    # Create new metric if it doesn't exist
    return metric_type(name, description, **kwargs)


# Prometheus metrics - only created once
def _initialize_metrics():
    global SEARCH_REQUESTS_TOTAL, SEARCH_RESPONSE_TIME, SEARCH_RESULTS_COUNT, CACHE_HIT_RATIO, ACTIVE_CONNECTIONS, REDIS_CONNECTIONS

    global _metrics_initialized
    if _metrics_initialized:
        return

    SEARCH_REQUESTS_TOTAL = _get_or_create_metric(
        Counter,
        "search_requests_total",
        "Total number of search requests",
        labelnames=["search_type", "cache_hit"],
    )

    SEARCH_RESPONSE_TIME = _get_or_create_metric(
        Histogram,
        "search_response_time_seconds",
        "Search response time in seconds",
        labelnames=["search_type"],
    )

    SEARCH_RESULTS_COUNT = _get_or_create_metric(
        Histogram,
        "search_results_count",
        "Number of results returned by search",
        labelnames=["search_type"],
    )

    CACHE_HIT_RATIO = _get_or_create_metric(
        Gauge,
        "cache_hit_ratio",
        "Cache hit ratio for search requests",
        labelnames=["search_type"],
    )

    ACTIVE_CONNECTIONS = _get_or_create_metric(
        Gauge, "active_connections", "Number of active database connections"
    )

    REDIS_CONNECTIONS = _get_or_create_metric(
        Gauge, "redis_connections", "Number of active Redis connections"
    )

    _metrics_initialized = True


# Initialize metrics immediately
_initialize_metrics()


class MetricsCollector:
    """Collect and expose metrics for observability."""

    def __init__(self):
        self.search_metrics = {}

    def record_search_request(
        self,
        search_type: str,
        cache_hit: bool,
        response_time: float,
        results_count: int,
    ):
        """Record search request metrics."""
        try:
            # Increment request counter
            SEARCH_REQUESTS_TOTAL.labels(
                search_type=search_type, cache_hit=str(cache_hit)
            ).inc()

            # Record response time
            SEARCH_RESPONSE_TIME.labels(search_type=search_type).observe(response_time)

            # Record results count
            SEARCH_RESULTS_COUNT.labels(search_type=search_type).observe(results_count)

            # Update cache hit ratio (simplified calculation)
            cache_hit_value = 1.0 if cache_hit else 0.0
            CACHE_HIT_RATIO.labels(search_type=search_type).set(cache_hit_value)

            logger.debug(
                f"Recorded metrics for {search_type} search: cache_hit={cache_hit}, "
                f"response_time={response_time:.3f}s, results={results_count}"
            )

        except Exception as e:
            logger.error(f"Error recording search metrics: {e}")

    def record_database_connections(self, count: int):
        """Record active database connections."""
        try:
            ACTIVE_CONNECTIONS.set(count)
        except Exception as e:
            logger.error(f"Error recording database connections: {e}")

    def record_redis_connections(self, count: int):
        """Record active Redis connections."""
        try:
            REDIS_CONNECTIONS.set(count)
        except Exception as e:
            logger.error(f"Error recording Redis connections: {e}")

    def get_metrics(self) -> str:
        """Get Prometheus metrics as string."""
        try:
            return generate_latest()
        except Exception as e:
            logger.error(f"Error generating metrics: {e}")
            return ""


# Global metrics collector instance
metrics_collector = MetricsCollector()
