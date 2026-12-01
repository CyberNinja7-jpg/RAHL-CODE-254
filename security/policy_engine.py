"""Rules that allow or block actions: path confinement and command blocklist."""
import re
from pathlib import Path

from config import settings
from config.permissions import BLOCKED_COMMAND_PATTERNS


class PolicyViolation(Exception):
    """Raised when an action breaks a policy rule."""


class PolicyEngine:
    def __init__(self, workspace=None, blocked_patterns=None, extra_rules=None):
        self.workspace = Path(workspace or settings.WORKSPACE_DIR).resolve()
        self.workspace.mkdir(parents=True, exist_ok=True)
        patterns = blocked_patterns if blocked_patterns is not None else BLOCKED_COMMAND_PATTERNS
        self._patterns = [re.compile(p, re.I) for p in patterns]
        # extra_rules: callables taking a command and returning a reason string or None
        self.extra_rules = list(extra_rules or [])

    def resolve_path(self, path):
        """Resolve a path and make sure it stays inside the workspace."""
        p = Path(str(path))
        full = (p if p.is_absolute() else self.workspace / p).resolve()
        if full != self.workspace and self.workspace not in full.parents:
            raise PolicyViolation(f"path escapes the workspace: {path}")
        return full

    def relative(self, full):
        try:
            return str(Path(full).resolve().relative_to(self.workspace)) or "."
        except ValueError:
            return str(full)

    def check_command(self, command):
        for pat in self._patterns:
            if pat.search(command):
                raise PolicyViolation(f"command blocked by policy: {command!r}")
        for rule in self.extra_rules:
            reason = rule(command)
            if reason:
                raise PolicyViolation(reason)
        return True

    def is_command_allowed(self, command):
        try:
            return self.check_command(command)
        except PolicyViolation:
            return False
