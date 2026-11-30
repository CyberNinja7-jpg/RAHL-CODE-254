"""Run shell commands inside the workspace and capture output."""
import os
import signal
import subprocess
import time
from dataclasses import dataclass

from config import settings

MAX_OUTPUT = 20000


@dataclass
class CommandResult:
    command: str
    returncode: int
    stdout: str
    stderr: str
    timed_out: bool
    duration: float

    @property
    def ok(self):
        return self.returncode == 0 and not self.timed_out

    def to_text(self):
        parts = []
        if self.stdout.strip():
            parts.append(self.stdout.rstrip())
        if self.stderr.strip():
            parts.append("[stderr]\n" + self.stderr.rstrip())
        body = "\n".join(parts) or "(no output)"
        status = "TIMED OUT" if self.timed_out else f"exit code {self.returncode}"
        return f"{body}\n[{status}, {self.duration:.2f}s]"


def _clip(text):
    if len(text) <= MAX_OUTPUT:
        return text
    half = MAX_OUTPUT // 2
    return text[:half] + "\n...[output truncated]...\n" + text[-half:]


class Terminal:
    def __init__(self, policy, monitor=None):
        self.policy = policy
        self.monitor = monitor

    def run(self, command, timeout=None, cwd=None, env_extra=None):
        self.policy.check_command(command)
        timeout = float(timeout or settings.COMMAND_TIMEOUT)
        workdir = self.policy.resolve_path(cwd) if cwd else self.policy.workspace
        env = os.environ.copy()
        env.update(env_extra or {})
        start = time.time()
        proc = subprocess.Popen(command, shell=True, cwd=str(workdir), stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True, env=env, start_new_session=True)
        timed_out = False
        try:
            out, err = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                proc.kill()
            out, err = proc.communicate()
        result = CommandResult(command, proc.returncode if proc.returncode is not None else -1,
                               _clip(out or ""), _clip(err or ""), timed_out, time.time() - start)
        if self.monitor:
            self.monitor.record(result)
        return result
