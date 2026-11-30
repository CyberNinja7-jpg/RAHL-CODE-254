"""Start, track and stop long-running background processes."""
import os
import signal
import subprocess
import tempfile
import time


class ProcessManager:
    def __init__(self, policy):
        self.policy = policy
        self._procs = {}
        self._next = 1

    def start(self, command, name=None):
        self.policy.check_command(command)
        log = tempfile.NamedTemporaryFile(prefix="rahl_proc_", suffix=".log", delete=False)
        proc = subprocess.Popen(command, shell=True, cwd=str(self.policy.workspace), stdout=log,
                                stderr=subprocess.STDOUT, start_new_session=True)
        pid_id = self._next
        self._next += 1
        self._procs[pid_id] = {"name": name or command[:40], "command": command, "proc": proc,
                               "log": log.name, "started": time.time()}
        return pid_id

    def list(self):
        rows = []
        for pid_id, info in self._procs.items():
            code = info["proc"].poll()
            rows.append({"id": pid_id, "name": info["name"], "pid": info["proc"].pid,
                         "running": code is None, "returncode": code,
                         "uptime": round(time.time() - info["started"], 1)})
        return rows

    def output(self, pid_id, tail=2000):
        info = self._procs[pid_id]
        try:
            with open(info["log"], "r", errors="replace") as f:
                data = f.read()
        except OSError:
            return ""
        return data[-tail:]

    def stop(self, pid_id):
        info = self._procs[pid_id]
        if info["proc"].poll() is None:
            try:
                os.killpg(info["proc"].pid, signal.SIGTERM)
                info["proc"].wait(timeout=5)
            except (ProcessLookupError, subprocess.TimeoutExpired):
                try:
                    os.killpg(info["proc"].pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
        return True

    def stop_all(self):
        for pid_id in list(self._procs):
            self.stop(pid_id)
