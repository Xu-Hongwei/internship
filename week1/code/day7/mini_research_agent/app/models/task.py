from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4
from time import perf_counter

TaskStatus = Literal["pending", "running", "success", "failed"]

@dataclass
class TaskRecord:

    task_name: str
    task_id: str = field(default_factory=lambda: str(uuid4()))

    status: TaskStatus = field(default="pending", init=False)

    started_at: datetime | None = field(default=None, init=False)
    finished_at: datetime | None = field(default=None, init=False)

    elapsed_seconds: float | None = field(default=None, init=False)
    error_message: str | None = field(default=None, init=False)

    _started_tick: float | None = field(default=None, init=False, repr=False)

    def start(self) -> None:
        if self.status != "pending":
            raise RuntimeError("只有 pending 状态的任务才能启动")

        self.started_at = datetime.now(timezone.utc)
        self._started_tick = perf_counter()
        self.status = "running"

    def succeed(self) -> None:
        self._finish("success")

    def fail(self, error_message: str) -> None:
        self._finish("failed")
        self.error_message = error_message

    def _finish(self, status: Literal["success", "failed"]) -> None:
        if self.status != "running" or self._started_tick is None:
            raise RuntimeError("只有 running 状态的任务才能结束")

        self.elapsed_seconds = perf_counter() - self._started_tick
        self.finished_at = datetime.now(timezone.utc)
        self.status = status
