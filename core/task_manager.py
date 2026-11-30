"""Track task state: pending, running, done, failed."""
import time
import uuid
from dataclasses import dataclass, field
from typing import Optional


class TaskStatus:
    PENDING = "pending"
    RUNNING = "running"
    DONE = "done"
    FAILED = "failed"


@dataclass
class Task:
    title: str
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])
    status: str = TaskStatus.PENDING
    result: Optional[str] = None
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)


class TaskManager:
    def __init__(self, db=None):
        self.db = db
        self.session_id = None
        self._tasks = []

    def reset(self, session_id=None):
        self.session_id = session_id
        self._tasks = []

    def add(self, title):
        task = Task(title=title)
        self._tasks.append(task)
        self._persist(task)
        return task

    def _persist(self, task):
        task.updated_at = time.time()
        if self.db is not None:
            self.db.execute(
                "INSERT OR REPLACE INTO tasks (id, session_id, title, status, result, created_at, updated_at) "
                "VALUES (?,?,?,?,?,?,?)",
                (task.id, self.session_id, task.title, task.status, task.result,
                 task.created_at, task.updated_at))

    def all(self):
        return list(self._tasks)

    def current(self):
        for t in self._tasks:
            if t.status == TaskStatus.RUNNING:
                return t
        return None

    def next_pending(self):
        for t in self._tasks:
            if t.status == TaskStatus.PENDING:
                return t
        return None

    def start_next(self):
        task = self.next_pending()
        if task:
            task.status = TaskStatus.RUNNING
            self._persist(task)
        return task

    def complete(self, task, result=None):
        task.status = TaskStatus.DONE
        task.result = result
        self._persist(task)

    def fail(self, task, error=None):
        task.status = TaskStatus.FAILED
        task.result = error
        self._persist(task)

    def complete_current(self, result=None):
        task = self.current() or self.start_next()
        if task:
            self.complete(task, result)
        return task

    def finish_all(self, success=True, result=None):
        for t in self._tasks:
            if t.status in (TaskStatus.PENDING, TaskStatus.RUNNING):
                (self.complete if success else self.fail)(t, result)

    def summary(self):
        counts = {}
        for t in self._tasks:
            counts[t.status] = counts.get(t.status, 0) + 1
        return counts

    def render(self):
        icons = {"pending": "[ ]", "running": "[~]", "done": "[x]", "failed": "[!]"}
        return "\n".join(f"{icons.get(t.status, '[ ]')} {t.title}" for t in self._tasks)
