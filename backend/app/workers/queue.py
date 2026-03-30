"""Simple async task queue using asyncio.

This module provides a lightweight, in-process task queue suitable for
development and small-scale deployments. For production workloads with
durability and retry requirements, replace with Celery, ARQ, or a
Redis-backed queue.

Usage:
    from app.workers.queue import task_queue

    # Submit a task
    await task_queue.enqueue(my_coroutine, arg1, arg2, kwarg1="value")

    # Start the worker (typically in app lifespan)
    await task_queue.start()

    # Graceful shutdown
    await task_queue.stop()
"""

import asyncio
import logging
import traceback
from dataclasses import dataclass, field
from typing import Any, Callable, Coroutine
from uuid import uuid4

logger = logging.getLogger(__name__)


@dataclass
class Task:
    """Represents a single queued task."""

    id: str
    func: Callable[..., Coroutine]
    args: tuple
    kwargs: dict
    created_at: float = field(default_factory=lambda: asyncio.get_event_loop().time())

    def __repr__(self) -> str:
        return f"Task(id={self.id!r}, func={self.func.__name__!r})"


class AsyncTaskQueue:
    """An asyncio-based in-process task queue.

    Tasks are placed into an asyncio.Queue and processed by a pool
    of worker coroutines running concurrently.

    Attributes:
        max_workers: Number of concurrent worker coroutines.
        max_queue_size: Maximum number of pending tasks (0 = unlimited).
    """

    def __init__(
        self,
        max_workers: int = 3,
        max_queue_size: int = 1000,
    ) -> None:
        self.max_workers = max_workers
        self.max_queue_size = max_queue_size
        self._queue: asyncio.Queue[Task | None] = asyncio.Queue(maxsize=max_queue_size)
        self._workers: list[asyncio.Task] = []
        self._running = False
        self._processed_count = 0
        self._failed_count = 0

    async def enqueue(
        self,
        func: Callable[..., Coroutine],
        *args: Any,
        **kwargs: Any,
    ) -> str:
        """Add a coroutine to the task queue.

        Args:
            func: An async callable to execute.
            *args: Positional arguments for the callable.
            **kwargs: Keyword arguments for the callable.

        Returns:
            The unique task ID.

        Raises:
            RuntimeError: If the queue is not running.
            asyncio.QueueFull: If the queue is at capacity.
        """
        if not self._running:
            logger.warning(
                "Task queue is not running; starting automatically for task %s",
                func.__name__,
            )
            await self.start()

        task_id = uuid4().hex[:12]
        task = Task(id=task_id, func=func, args=args, kwargs=kwargs)

        try:
            self._queue.put_nowait(task)
        except asyncio.QueueFull:
            logger.error("Task queue is full; dropping task %s", task)
            raise

        logger.info("Enqueued %s (queue size: %d)", task, self._queue.qsize())
        return task_id

    async def start(self) -> None:
        """Start the worker pool."""
        if self._running:
            logger.warning("Task queue is already running")
            return

        self._running = True
        self._workers = [
            asyncio.create_task(self._worker(i))
            for i in range(self.max_workers)
        ]
        logger.info(
            "Task queue started with %d workers (max queue: %d)",
            self.max_workers,
            self.max_queue_size,
        )

    async def stop(self, timeout: float = 10.0) -> None:
        """Gracefully stop the worker pool.

        Sends sentinel values to each worker and waits for them to
        finish their current task (up to the timeout).

        Args:
            timeout: Maximum seconds to wait for workers to drain.
        """
        if not self._running:
            return

        self._running = False
        logger.info("Stopping task queue (pending: %d)...", self._queue.qsize())

        # Send sentinel values to signal workers to stop
        for _ in self._workers:
            await self._queue.put(None)

        # Wait for workers to finish with a timeout
        done, pending = await asyncio.wait(
            self._workers,
            timeout=timeout,
        )

        for task in pending:
            task.cancel()

        self._workers.clear()
        logger.info(
            "Task queue stopped. Processed: %d, Failed: %d",
            self._processed_count,
            self._failed_count,
        )

    async def _worker(self, worker_id: int) -> None:
        """Worker coroutine that processes tasks from the queue.

        Args:
            worker_id: Numeric identifier for logging.
        """
        logger.debug("Worker %d started", worker_id)

        while True:
            task = await self._queue.get()

            # Sentinel value signals shutdown
            if task is None:
                self._queue.task_done()
                logger.debug("Worker %d received shutdown signal", worker_id)
                break

            try:
                logger.debug("Worker %d executing %s", worker_id, task)
                await task.func(*task.args, **task.kwargs)
                self._processed_count += 1
                logger.info("Worker %d completed %s", worker_id, task)
            except Exception:
                self._failed_count += 1
                logger.error(
                    "Worker %d failed on %s:\n%s",
                    worker_id,
                    task,
                    traceback.format_exc(),
                )
            finally:
                self._queue.task_done()

    @property
    def pending_count(self) -> int:
        """Number of tasks waiting to be processed."""
        return self._queue.qsize()

    @property
    def stats(self) -> dict[str, Any]:
        """Return queue statistics."""
        return {
            "running": self._running,
            "workers": len(self._workers),
            "pending": self._queue.qsize(),
            "processed": self._processed_count,
            "failed": self._failed_count,
        }


# ---------------------------------------------------------------------------
# Module-level singleton
# ---------------------------------------------------------------------------

task_queue = AsyncTaskQueue(max_workers=3, max_queue_size=1000)
