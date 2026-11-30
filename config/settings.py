"""Central settings loaded from environment / .env."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _load_env(path=BASE_DIR / ".env"):
    if path.exists():
        for line in path.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


_load_env()


def _int(name, default):
    try:
        return int(os.getenv(name, default))
    except (TypeError, ValueError):
        return default


PROVIDER = os.getenv("RAHL_PROVIDER", "anthropic").lower()
MODEL_NAME = os.getenv("RAHL_MODEL", "") or "claude-sonnet-5-5"
FAST_MODEL = os.getenv("RAHL_FAST_MODEL", "") or MODEL_NAME
PLAN_MODEL = os.getenv("RAHL_PLAN_MODEL", "") or MODEL_NAME
API_KEY = (os.getenv("RAHL_API_KEY", "") or os.getenv("ANTHROPIC_API_KEY", "")
           or os.getenv("OPENAI_API_KEY", ""))
API_BASE_URL = os.getenv("RAHL_API_BASE_URL", "")

WORKSPACE_DIR = Path(os.getenv("RAHL_WORKSPACE", str(BASE_DIR / "workspace")))
DB_PATH = os.getenv("RAHL_DB_PATH", "") or str(BASE_DIR / "rahl.db")
AUDIT_LOG_PATH = os.getenv("RAHL_AUDIT_LOG", "") or str(BASE_DIR / "audit.log")

MAX_TOKENS = _int("RAHL_MAX_TOKENS", 4096)
CONTEXT_TOKEN_BUDGET = _int("RAHL_CONTEXT_BUDGET", 60000)
MAX_STEPS = _int("RAHL_MAX_STEPS", 30)
COMMAND_TIMEOUT = _int("RAHL_COMMAND_TIMEOUT", 60)
PERMISSION_PRESET = os.getenv("RAHL_PERMISSIONS", "") or "standard"
