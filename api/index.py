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
