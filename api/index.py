<<<<<<< HEAD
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
=======
import json
import os
import tempfile
from http.server import BaseHTTPRequestHandler

from storage.database import Database
from interface.dashboard import Dashboard

db_path = os.path.join(tempfile.gettempdir(), "rahl_dashboard.db")
db = Database(db_path)
dashboard = Dashboard(db)


class handler(BaseHTTPRequestHandler):

    def do_GET(self):
        if self.path.startswith("/api/state"):
            body = json.dumps(dashboard.state(), default=str).encode()
            content_type = "application/json"
        else:
            body = dashboard.render_html().encode()
            content_type = "text/html; charset=utf-8"

        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass
>>>>>>> de3e2e08183673b7df55545a31f9680fded6200f
