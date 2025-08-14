#!/usr/bin/env python3
"""
Shopify Metrics Module

This module provides metrics and monitoring functionality for Shopify operations.
Extracted from shopify_import_service.py for better modularity.
"""

import logging
import time
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)

# Constants
DEFAULT_METRIC_WINDOW = 3600  # 1 hour
DEFAULT_MAX_METRICS = 1000


@dataclass
class ImportMetrics:
    """Metrics for import operations."""

    total_imports: int = 0
    successful_imports: int = 0
    failed_imports: int = 0
    total_products: int = 0
    total_duration: float = 0.0
    avg_duration: float = 0.0
    last_import_time: Optional[datetime] = None
    import_history: list = field(default_factory=list)


@dataclass
class APIMetrics:
    """Metrics for API operations."""

    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    total_response_time: float = 0.0
    avg_response_time: float = 0.0
    rate_limit_hits: int = 0
    circuit_breaker_trips: int = 0
    last_request_time: Optional[datetime] = None


class ShopifyMetrics:
    """
    Metrics collection and monitoring for Shopify operations.

    Provides comprehensive metrics tracking for import and API operations.
    """

    def __init__(self):
        """Initialize the Shopify metrics collector."""
        self.import_metrics = ImportMetrics()
        self.api_metrics = APIMetrics()
        self.metrics_history = []

        logger.info("Initialized ShopifyMetrics")

    def record_import_start(
        self, import_id: str, store_id: Optional[str] = None
    ) -> str:
        """
        Record the start of an import operation.

        Args:
            import_id: Import identifier
            store_id: Store identifier

        Returns:
            Import identifier
        """
        import_record = {
            "import_id": import_id,
            "store_id": store_id,
            "start_time": datetime.now(),
            "status": "started",
        }

        self.import_metrics.import_history.append(import_record)
        self.import_metrics.total_imports += 1
        self.import_metrics.last_import_time = datetime.now()

        logger.debug(f"Recorded import start: {import_id}")
        return import_id

    def record_import_completion(
        self,
        import_id: str,
        success: bool,
        product_count: int = 0,
        duration: float = 0.0,
        error: Optional[str] = None,
    ) -> None:
        """
        Record the completion of an import operation.

        Args:
            import_id: Import identifier
            success: Whether the import was successful
            product_count: Number of products imported
            duration: Duration of the import in seconds
            error: Error message if failed
        """
        # Find the import record
        import_record = None
        for record in self.import_metrics.import_history:
            if record.get("import_id") == import_id:
                import_record = record
                break

        if import_record:
            import_record.update(
                {
                    "end_time": datetime.now(),
                    "status": "completed" if success else "failed",
                    "success": success,
                    "product_count": product_count,
                    "duration": duration,
                    "error": error,
                }
            )

        # Update metrics
        if success:
            self.import_metrics.successful_imports += 1
            self.import_metrics.total_products += product_count
        else:
            self.import_metrics.failed_imports += 1

        self.import_metrics.total_duration += duration

        # Calculate average duration
        if self.import_metrics.successful_imports > 0:
            self.import_metrics.avg_duration = (
                self.import_metrics.total_duration
                / self.import_metrics.successful_imports
            )

        logger.debug(
            f"Recorded import completion: {import_id} - success: {success}, "
            f"products: {product_count}, duration: {duration:.2f}s"
        )

    def record_api_request(
        self,
        endpoint: str,
        success: bool,
        response_time: float = 0.0,
        error: Optional[str] = None,
    ) -> None:
        """
        Record an API request.

        Args:
            endpoint: API endpoint
            success: Whether the request was successful
            response_time: Response time in seconds
            error: Error message if failed
        """
        self.api_metrics.total_requests += 1
        self.api_metrics.total_response_time += response_time
        self.api_metrics.last_request_time = datetime.now()

        if success:
            self.api_metrics.successful_requests += 1
        else:
            self.api_metrics.failed_requests += 1

        # Calculate average response time
        if self.api_metrics.total_requests > 0:
            self.api_metrics.avg_response_time = (
                self.api_metrics.total_response_time / self.api_metrics.total_requests
            )

        # Record in history
        request_record = {
            "timestamp": datetime.now(),
            "endpoint": endpoint,
            "success": success,
            "response_time": response_time,
            "error": error,
        }

        self.metrics_history.append(request_record)

        # Trim history if too long
        if len(self.metrics_history) > DEFAULT_MAX_METRICS:
            self.metrics_history = self.metrics_history[-DEFAULT_MAX_METRICS:]

        logger.debug(
            f"Recorded API request: {endpoint} - success: {success}, "
            f"response_time: {response_time:.2f}s"
        )

    def record_rate_limit_hit(self) -> None:
        """Record a rate limit hit."""
        self.api_metrics.rate_limit_hits += 1
        logger.debug("Recorded rate limit hit")

    def record_circuit_breaker_trip(self) -> None:
        """Record a circuit breaker trip."""
        self.api_metrics.circuit_breaker_trips += 1
        logger.debug("Recorded circuit breaker trip")

    def get_import_metrics(self) -> Dict[str, Any]:
        """
        Get import metrics summary.

        Returns:
            Dictionary with import metrics
        """
        success_rate = 0.0
        if self.import_metrics.total_imports > 0:
            success_rate = (
                self.import_metrics.successful_imports
                / self.import_metrics.total_imports
            ) * 100

        return {
            "total_imports": self.import_metrics.total_imports,
            "successful_imports": self.import_metrics.successful_imports,
            "failed_imports": self.import_metrics.failed_imports,
            "success_rate": round(success_rate, 2),
            "total_products": self.import_metrics.total_products,
            "avg_duration": round(self.import_metrics.avg_duration, 2),
            "last_import_time": (
                self.import_metrics.last_import_time.isoformat()
                if self.import_metrics.last_import_time
                else None
            ),
        }

    def get_api_metrics(self) -> Dict[str, Any]:
        """
        Get API metrics summary.

        Returns:
            Dictionary with API metrics
        """
        success_rate = 0.0
        if self.api_metrics.total_requests > 0:
            success_rate = (
                self.api_metrics.successful_requests / self.api_metrics.total_requests
            ) * 100

        return {
            "total_requests": self.api_metrics.total_requests,
            "successful_requests": self.api_metrics.successful_requests,
            "failed_requests": self.api_metrics.failed_requests,
            "success_rate": round(success_rate, 2),
            "avg_response_time": round(self.api_metrics.avg_response_time, 2),
            "rate_limit_hits": self.api_metrics.rate_limit_hits,
            "circuit_breaker_trips": self.api_metrics.circuit_breaker_trips,
            "last_request_time": (
                self.api_metrics.last_request_time.isoformat()
                if self.api_metrics.last_request_time
                else None
            ),
        }

    def get_metrics_summary(self) -> Dict[str, Any]:
        """
        Get comprehensive metrics summary.

        Returns:
            Dictionary with all metrics
        """
        return {
            "import_metrics": self.get_import_metrics(),
            "api_metrics": self.get_api_metrics(),
            "timestamp": datetime.now().isoformat(),
        }

    def get_recent_activity(self, hours: int = 24) -> Dict[str, Any]:
        """
        Get recent activity metrics.

        Args:
            hours: Number of hours to look back

        Returns:
            Dictionary with recent activity
        """
        cutoff_time = datetime.now().timestamp() - (hours * 3600)

        recent_imports = [
            record
            for record in self.import_metrics.import_history
            if record.get("start_time")
            and record["start_time"].timestamp() > cutoff_time
        ]

        recent_requests = [
            record
            for record in self.metrics_history
            if record.get("timestamp") and record["timestamp"].timestamp() > cutoff_time
        ]

        return {
            "recent_imports": len(recent_imports),
            "recent_requests": len(recent_requests),
            "hours": hours,
            "imports": recent_imports,
            "requests": recent_requests,
        }

    def get_performance_trends(self) -> Dict[str, Any]:
        """
        Get performance trends.

        Returns:
            Dictionary with performance trends
        """
        if not self.metrics_history:
            return {"trends": "No data available"}

        # Calculate trends for last 100 requests
        recent_requests = self.metrics_history[-100:]

        if not recent_requests:
            return {"trends": "No recent data"}

        response_times = [
            req["response_time"] for req in recent_requests if req.get("response_time")
        ]

        if response_times:
            avg_response_time = sum(response_times) / len(response_times)
            max_response_time = max(response_times)
            min_response_time = min(response_times)
        else:
            avg_response_time = max_response_time = min_response_time = 0.0

        return {
            "avg_response_time": round(avg_response_time, 2),
            "max_response_time": round(max_response_time, 2),
            "min_response_time": round(min_response_time, 2),
            "total_requests_analyzed": len(recent_requests),
        }

    def reset_metrics(self) -> None:
        """Reset all metrics."""
        self.import_metrics = ImportMetrics()
        self.api_metrics = APIMetrics()
        self.metrics_history = []

        logger.info("Reset all metrics")

    def export_metrics(self) -> Dict[str, Any]:
        """
        Export all metrics for external use.

        Returns:
            Dictionary with all metrics data
        """
        return {
            "import_metrics": self.import_metrics.__dict__,
            "api_metrics": self.api_metrics.__dict__,
            "metrics_history": self.metrics_history,
            "export_timestamp": datetime.now().isoformat(),
        }

    def get_health_status(self) -> Dict[str, Any]:
        """
        Get health status based on metrics.

        Returns:
            Dictionary with health status
        """
        health_status = "healthy"
        issues = []

        # Check import success rate
        if self.import_metrics.total_imports > 0:
            success_rate = (
                self.import_metrics.successful_imports
                / self.import_metrics.total_imports
            ) * 100
            if success_rate < 80:
                health_status = "warning"
                issues.append(f"Low import success rate: {success_rate:.1f}%")

        # Check API success rate
        if self.api_metrics.total_requests > 0:
            api_success_rate = (
                self.api_metrics.successful_requests / self.api_metrics.total_requests
            ) * 100
            if api_success_rate < 90:
                health_status = "warning"
                issues.append(f"Low API success rate: {api_success_rate:.1f}%")

        # Check response times
        if self.api_metrics.avg_response_time > 5.0:
            health_status = "warning"
            issues.append(
                f"High average response time: {self.api_metrics.avg_response_time:.2f}s"
            )

        # Check rate limiting
        if self.api_metrics.rate_limit_hits > 10:
            health_status = "warning"
            issues.append(f"High rate limit hits: {self.api_metrics.rate_limit_hits}")

        return {
            "status": health_status,
            "issues": issues,
            "timestamp": datetime.now().isoformat(),
        }
