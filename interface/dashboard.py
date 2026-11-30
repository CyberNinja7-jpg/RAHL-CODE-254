"""Status dashboard for sessions, tasks and the audit trail (text and tiny web server)."""
import html
import json
import time
from http.server import BaseHTTPRequestHandler, HTTPServer


class Dashboard:
    def __init__(self, db, monitor=None):
        self.db = db
        self.monitor = monitor

    def state(self):
        return {
            "sessions": self.db.query("SELECT id, goal, status, created_at FROM sessions ORDER BY created_at DESC LIMIT 10"),
            "task_counts": self.db.query("SELECT status, COUNT(*) AS n FROM tasks GROUP BY status"),
            "audit": self.db.query("SELECT ts, actor, action, allowed FROM audit ORDER BY id DESC LIMIT 15"),
            "executions": self.monitor.stats() if self.monitor else {},
        }

    def render_text(self):
        s = self.state()
        fmt = lambda t: time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t))
        out = ["=== RAHL dashboard ===", "", "Recent sessions:"]
        out += [f"  {r['id']}  {r['status']:<8} {fmt(r['created_at'])}  {r['goal'][:60]}" for r in s["sessions"]] or ["  (none)"]
        out += ["", "Tasks: " + (", ".join(f"{r['status']}={r['n']}" for r in s["task_counts"]) or "none")]
        if s["executions"]:
            out.append("Executions: " + self.monitor.report())
        out += ["", "Recent audit entries:"]
        out += [f"  {fmt(r['ts'])}  {'ok ' if r['allowed'] else 'DENIED'} {r['actor']}: {r['action']}" for r in s["audit"]] or ["  (none)"]
        return "\n".join(out)

    def render_html(self):
        return ("<!doctype html><meta charset=utf-8><title>RAHL dashboard</title>"
                "<meta http-equiv=refresh content=5>"
                "<body style='font-family:monospace;background:#111;color:#ddd;padding:1rem'>"
                f"<pre>{html.escape(self.render_text())}</pre></body>")

    def serve(self, port=8765, host="127.0.0.1"):
        dash = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path.startswith("/api/state"):
                    body, ctype = json.dumps(dash.state(), default=str).encode(), "application/json"
                else:
                    body, ctype = dash.render_html().encode(), "text/html; charset=utf-8"
                self.send_response(200)
                self.send_header("Content-Type", ctype)
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args):
                pass

        server = HTTPServer((host, port), Handler)
        print(f"Dashboard on http://{host}:{port}  (Ctrl+C to stop)")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            server.server_close()
