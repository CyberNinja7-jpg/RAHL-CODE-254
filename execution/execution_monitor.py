<<<<<<< HEAD
"""Watch executions for slowness and failures; keeps an in-memory window of recent runs."""
=======
<<<<<<< HEAD
"""Watch executions for slowness and failures; keeps an in-memory window of recent runs."""
=======
"""Watch executions for slowness and failures."""
>>>>>>> 77e69b8b598dde4fbf7208e24cf1d16f445d645e
>>>>>>> de3e2e08183673b7df55545a31f9680fded6200f
import time
from collections import deque


class ExecutionMonitor:
    def __init__(self, history=200, slow_seconds=30.0):
        self.runs = deque(maxlen=history)
        self.slow_seconds = slow_seconds

    def record(self, result):
        self.runs.append({
            "ts": time.time(), "command": result.command, "returncode": result.returncode,
<<<<<<< HEAD
=======
<<<<<<< HEAD
>>>>>>> de3e2e08183673b7df55545a31f9680fded6200f
            "duration": result.duration, "timed_out": result.timed_out,
            "cancelled": getattr(result, "cancelled", False), "cpu": getattr(result, "cpu", 0.0),
            "backend": getattr(result, "backend", ""), "network": getattr(result, "network", False)})

    def failures(self):
        return [r for r in self.runs if r["returncode"] != 0 or r["timed_out"] or r["cancelled"]]
<<<<<<< HEAD
=======
=======
            "duration": result.duration, "timed_out": result.timed_out})

    def failures(self):
        return [r for r in self.runs if r["returncode"] != 0 or r["timed_out"]]
>>>>>>> 77e69b8b598dde4fbf7208e24cf1d16f445d645e
>>>>>>> de3e2e08183673b7df55545a31f9680fded6200f

    def slow_runs(self):
        return [r for r in self.runs if r["duration"] >= self.slow_seconds]

    def stats(self):
        total = len(self.runs)
        durations = [r["duration"] for r in self.runs]
        return {
            "total": total,
            "failed": len(self.failures()),
            "timed_out": sum(1 for r in self.runs if r["timed_out"]),
<<<<<<< HEAD
=======
<<<<<<< HEAD
>>>>>>> de3e2e08183673b7df55545a31f9680fded6200f
            "cancelled": sum(1 for r in self.runs if r["cancelled"]),
            "failure_rate": (len(self.failures()) / total) if total else 0.0,
            "avg_duration": (sum(durations) / total) if total else 0.0,
            "max_duration": max(durations) if durations else 0.0,
            "total_cpu": sum(r["cpu"] for r in self.runs),
            "with_network": sum(1 for r in self.runs if r["network"]),
<<<<<<< HEAD
=======
=======
            "failure_rate": (len(self.failures()) / total) if total else 0.0,
            "avg_duration": (sum(durations) / total) if total else 0.0,
            "max_duration": max(durations) if durations else 0.0,
>>>>>>> 77e69b8b598dde4fbf7208e24cf1d16f445d645e
>>>>>>> de3e2e08183673b7df55545a31f9680fded6200f
        }

    def report(self):
        s = self.stats()
        return (f"{s['total']} runs, {s['failed']} failed ({s['failure_rate']:.0%}), "
<<<<<<< HEAD
                f"{s['timed_out']} timed out, {s['cancelled']} cancelled, "
                f"avg {s['avg_duration']:.2f}s, max {s['max_duration']:.2f}s, cpu {s['total_cpu']:.2f}s")
=======
<<<<<<< HEAD
                f"{s['timed_out']} timed out, {s['cancelled']} cancelled, "
                f"avg {s['avg_duration']:.2f}s, max {s['max_duration']:.2f}s, cpu {s['total_cpu']:.2f}s")
=======
                f"{s['timed_out']} timed out, avg {s['avg_duration']:.2f}s, max {s['max_duration']:.2f}s")
>>>>>>> 77e69b8b598dde4fbf7208e24cf1d16f445d645e
>>>>>>> de3e2e08183673b7df55545a31f9680fded6200f
