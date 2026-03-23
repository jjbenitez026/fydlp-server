import queue
import threading
import time
from dataclasses import dataclass, field
from typing import Optional, Callable
import uuid


@dataclass
class DownloadTask:
    id: str
    url: str
    folder: str
    format: str = "best"
    status: str = "pending"
    error: Optional[str] = None
    created_at: float = field(default_factory=time.time)


class QueueManager:
    def __init__(self):
        self._queue: queue.Queue[DownloadTask] = queue.Queue()
        self._active_task: Optional[DownloadTask] = None
        self._lock = threading.Lock()
        self._worker_thread: Optional[threading.Thread] = None
        self._running = False
        self._tasks: dict[str, DownloadTask] = {}
        self._on_task_complete: Optional[Callable[[DownloadTask], None]] = None

    def set_task_complete_callback(self, callback: Callable[[DownloadTask], None]):
        self._on_task_complete = callback

    def add_task(self, url: str, folder: str, format: str = "best") -> DownloadTask:
        task = DownloadTask(
            id=str(uuid.uuid4())[:8],
            url=url,
            folder=folder,
            format=format
        )
        self._tasks[task.id] = task
        
        with self._lock:
            self._queue.put(task)
        
        if not self._running or self._worker_thread is None or not self._worker_thread.is_alive():
            self._start_worker()
        
        return task

    def _start_worker(self):
        self._running = True
        self._worker_thread = threading.Thread(target=self._process_queue, daemon=True)
        self._worker_thread.start()

    def _process_queue(self):
        while True:
            try:
                task = self._queue.get(timeout=1)
            except queue.Empty:
                with self._lock:
                    if self._queue.empty() and self._active_task is None:
                        self._running = False
                        break
                continue

            with self._lock:
                self._active_task = task
                task.status = "processing"

            try:
                if self._on_task_complete:
                    self._on_task_complete(task)
            finally:
                with self._lock:
                    self._active_task = None
                self._queue.task_done()

    def get_status(self) -> dict:
        with self._lock:
            pending = [t.id for t in self._queue.queue]
            return {
                "active": self._active_task.id if self._active_task else None,
                "active_status": self._active_task.status if self._active_task else None,
                "active_url": self._active_task.url if self._active_task else None,
                "pending_count": self._queue.qsize(),
                "pending": pending
            }

    def remove_task(self, task_id: str) -> bool:
        with self._lock:
            if self._active_task and self._active_task.id == task_id:
                return False
            
            new_queue = queue.Queue()
            removed = False
            while not self._queue.empty():
                task = self._queue.get()
                if task.id == task_id:
                    removed = True
                else:
                    new_queue.put(task)
            
            self._queue = new_queue
            
            if task_id in self._tasks:
                del self._tasks[task_id]
            
            return removed

    def get_task(self, task_id: str) -> Optional[DownloadTask]:
        return self._tasks.get(task_id)


queue_manager = QueueManager()
