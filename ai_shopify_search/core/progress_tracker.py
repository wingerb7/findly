#!/usr/bin/env python3
"""
Progress Tracking Service

Handles progress tracking for long-running operations like Shopify imports.
"""

import asyncio
import logging
import time
import uuid
from dataclasses import asdict, dataclass
from enum import Enum
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


class ImportStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class ImportProgress:
    """Progress information for an import operation."""

    id: str
    status: ImportStatus
    total_items: int
    processed_items: int
    current_step: str
    percentage: float
    start_time: float
    estimated_completion: Optional[float] = None
    errors: list = None
    warnings: list = None

    def __post_init__(self):
        if self.errors is None:
            self.errors = []
        if self.warnings is None:
            self.warnings = []

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            **asdict(self),
            "status": self.status.value,
            "elapsed_time": time.time() - self.start_time,
            "remaining_time": (
                self.estimated_completion - time.time()
                if self.estimated_completion
                else None
            ),
        }


class ProgressTracker:
    """Manages progress tracking for import operations."""

    def __init__(self):
        self._imports: Dict[str, ImportProgress] = {}
        self._lock = asyncio.Lock()

    async def create_import(self, total_items: int = 0) -> str:
        """Create a new import progress tracker."""
        async with self._lock:
            import_id = str(uuid.uuid4())
            self._imports[import_id] = ImportProgress(
                id=import_id,
                status=ImportStatus.PENDING,
                total_items=total_items,
                processed_items=0,
                current_step="Initializing...",
                percentage=0.0,
                start_time=time.time(),
            )
            logger.info(f"Created import progress tracker: {import_id}")
            return import_id

    async def update_progress(
        self,
        import_id: str,
        processed_items: int,
        current_step: str,
        total_items: Optional[int] = None,
    ) -> bool:
        """Update progress for an import operation."""
        async with self._lock:
            if import_id not in self._imports:
                logger.warning(f"Import ID not found: {import_id}")
                return False

            progress = self._imports[import_id]
            progress.processed_items = processed_items
            progress.current_step = current_step

            if total_items is not None:
                progress.total_items = total_items

            # Calculate percentage
            if progress.total_items > 0:
                progress.percentage = min(
                    100.0, (processed_items / progress.total_items) * 100
                )
            else:
                progress.percentage = 0.0

            # Estimate completion time
            if progress.percentage > 0:
                elapsed = time.time() - progress.start_time
                if progress.percentage < 100:
                    estimated_total = elapsed / (progress.percentage / 100)
                    progress.estimated_completion = (
                        progress.start_time + estimated_total
                    )
                else:
                    progress.estimated_completion = time.time()

            # Update status
            if progress.status == ImportStatus.PENDING:
                progress.status = ImportStatus.IN_PROGRESS

            logger.debug(
                f"Updated progress for {import_id}: {progress.percentage:.1f}% - {current_step}"
            )
            return True

    async def complete_import(self, import_id: str, success: bool = True) -> bool:
        """Mark an import as completed."""
        async with self._lock:
            if import_id not in self._imports:
                return False

            progress = self._imports[import_id]
            progress.status = ImportStatus.COMPLETED if success else ImportStatus.FAILED
            progress.processed_items = progress.total_items
            progress.percentage = 100.0 if success else progress.percentage
            progress.current_step = "Completed" if success else "Failed"
            progress.estimated_completion = time.time()

            logger.info(
                f"Import {import_id} completed with status: {progress.status.value}"
            )
            return True

    async def add_error(self, import_id: str, error: str) -> bool:
        """Add an error to the import progress."""
        async with self._lock:
            if import_id not in self._imports:
                return False

            self._imports[import_id].errors.append(error)
            logger.error(f"Import {import_id} error: {error}")
            return True

    async def add_warning(self, import_id: str, warning: str) -> bool:
        """Add a warning to the import progress."""
        async with self._lock:
            if import_id not in self._imports:
                return False

            self._imports[import_id].warnings.append(warning)
            logger.warning(f"Import {import_id} warning: {warning}")
            return True

    async def get_progress(self, import_id: str) -> Optional[Dict[str, Any]]:
        """Get progress information for an import."""
        async with self._lock:
            if import_id not in self._imports:
                return None

            return self._imports[import_id].to_dict()

    async def list_imports(self) -> Dict[str, Dict[str, Any]]:
        """List all import operations."""
        async with self._lock:
            return {
                import_id: progress.to_dict()
                for import_id, progress in self._imports.items()
            }

    async def cleanup_old_imports(self, max_age_hours: int = 24) -> int:
        """Clean up old completed imports."""
        async with self._lock:
            current_time = time.time()
            max_age_seconds = max_age_hours * 3600

            to_remove = []
            for import_id, progress in self._imports.items():
                if (
                    progress.status
                    in [
                        ImportStatus.COMPLETED,
                        ImportStatus.FAILED,
                        ImportStatus.CANCELLED,
                    ]
                    and current_time - progress.start_time > max_age_seconds
                ):
                    to_remove.append(import_id)

            for import_id in to_remove:
                del self._imports[import_id]

            if to_remove:
                logger.info(f"Cleaned up {len(to_remove)} old import records")

            return len(to_remove)


# Global progress tracker instance
progress_tracker = ProgressTracker()
