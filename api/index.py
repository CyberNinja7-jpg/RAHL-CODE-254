"""Serverless entry point (e.g. Vercel). Read-only dashboard: no agent is attached, so builds are disabled.
The database lives in the temp directory, which is empty on a fresh instance. Run `python3 main.py --dashboard`
locally to see real data and to start builds."""
import os
import sys
import tempfile
from http.server import BaseHTTPRequestHandler

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from interface.dashboard import Dashboard          # noqa: E402
from storage.database import Database              # noqa: E402

_dash = Dashboard(Database(os.path.join(tempfile.gettempdir(), "rahl_dashboard.db")),
                  workspace=tempfile.gettempdir())
_Impl = _dash.make_handler()


class handler(_Impl, BaseHTTPRequestHandler):
    pass
