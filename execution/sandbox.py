<<<<<<< HEAD
"""Isolated execution for untrusted Python snippets (throwaway dir, no network, resource limits)."""
=======
<<<<<<< HEAD
"""Isolated execution for untrusted Python snippets (throwaway dir, no network, resource limits)."""
=======
"""Isolated execution for untrusted Python snippets."""
>>>>>>> 77e69b8b598dde4fbf7208e24cf1d16f445d645e
>>>>>>> de3e2e08183673b7df55545a31f9680fded6200f
import os
import shutil
import subprocess
import sys
import time
import uuid

<<<<<<< HEAD
=======
<<<<<<< HEAD
>>>>>>> de3e2e08183673b7df55545a31f9680fded6200f
from execution import boundary
from execution.terminal import CommandResult, _clip, kill_group


class Sandbox:
    def __init__(self, policy, backend=None):
        self.policy = policy
        self.root = policy.workspace / ".sandbox"
        self.backend = backend or boundary.detect_backend()

    def run_python(self, code, timeout=10, memory_mb=512, network=False):
<<<<<<< HEAD
=======
=======
from execution.terminal import CommandResult, _clip


class Sandbox:
    """Runs Python in a throwaway directory with CPU, memory and file-size limits (POSIX)."""

    def __init__(self, policy):
        self.policy = policy
        self.root = policy.workspace / ".sandbox"

    @staticmethod
    def _limits(memory_mb, cpu_seconds):
        def apply():
            try:
                import resource
                resource.setrlimit(resource.RLIMIT_CPU, (cpu_seconds, cpu_seconds + 1))
                resource.setrlimit(resource.RLIMIT_AS, (memory_mb * 1024 * 1024,) * 2)
                resource.setrlimit(resource.RLIMIT_FSIZE, (20 * 1024 * 1024,) * 2)
            except Exception:
                pass
            os.setsid()
        return apply

    def run_python(self, code, timeout=10, memory_mb=512):
>>>>>>> 77e69b8b598dde4fbf7208e24cf1d16f445d645e
>>>>>>> de3e2e08183673b7df55545a31f9680fded6200f
        self.root.mkdir(parents=True, exist_ok=True)
        workdir = self.root / uuid.uuid4().hex[:8]
        workdir.mkdir()
        script = workdir / "snippet.py"
        script.write_text(code, encoding="utf-8")
<<<<<<< HEAD
=======
<<<<<<< HEAD
>>>>>>> de3e2e08183673b7df55545a31f9680fded6200f
        env = boundary.scrub_env({"PYTHONIOENCODING": "utf-8"}, home=workdir)
        argv, effective_net = boundary.wrap_command([sys.executable, "-I", str(script)],
                                                    self.policy.workspace, network, self.backend)
        start, timed_out = time.time(), False
        proc = subprocess.Popen(argv, cwd=str(workdir), env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                text=True, preexec_fn=boundary.make_preexec(int(timeout) + 1, memory_mb))
        try:
            out, err = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            kill_group(proc)
            out, err = proc.communicate()
        finally:
            shutil.rmtree(workdir, ignore_errors=True)
        rc = proc.returncode if proc.returncode is not None else -9
        return CommandResult("python snippet", rc, _clip(out or ""), _clip(err or ""), timed_out,
                             time.time() - start, backend=self.backend, network=effective_net)
<<<<<<< HEAD
=======
=======
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "PYTHONIOENCODING": "utf-8", "HOME": str(workdir)}
        start = time.time()
        timed_out = False
        try:
            proc = subprocess.run([sys.executable, "-I", str(script)], cwd=str(workdir), env=env,
                                  capture_output=True, text=True, timeout=timeout,
                                  preexec_fn=self._limits(memory_mb, int(timeout) + 1))
            out, err, rc = proc.stdout, proc.stderr, proc.returncode
        except subprocess.TimeoutExpired as e:
            timed_out = True
            out = (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
            err = (e.stderr or b"").decode() if isinstance(e.stderr, bytes) else (e.stderr or "")
            rc = -9
        finally:
            shutil.rmtree(workdir, ignore_errors=True)
        return CommandResult("python snippet", rc, _clip(out), _clip(err), timed_out, time.time() - start)
>>>>>>> 77e69b8b598dde4fbf7208e24cf1d16f445d645e
>>>>>>> de3e2e08183673b7df55545a31f9680fded6200f
