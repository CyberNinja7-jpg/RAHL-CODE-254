"""RAHL modern dark workspace dashboard."""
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
            "sessions": self.db.query(
                "SELECT id, goal, status, created_at FROM sessions ORDER BY created_at DESC LIMIT 10"
            ),
            "task_counts": self.db.query(
                "SELECT status, COUNT(*) AS n FROM tasks GROUP BY status"
            ),
            "audit": self.db.query(
                "SELECT ts, actor, action, allowed FROM audit ORDER BY id DESC LIMIT 15"
            ),
            "executions": self.monitor.stats() if self.monitor else {},
        }

    def render_text(self):
        s = self.state()
        fmt = lambda t: time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t))
        out = ["=== RAHL dashboard ===", "", "Recent sessions:"]
        out += [
            f"  {r['id']}  {r['status']:<8} {fmt(r['created_at'])}  {r['goal'][:60]}"
            for r in s["sessions"]
        ] or ["  (none)"]
        out += [
            "",
            "Tasks: " + (
                ", ".join(f"{r['status']}={r['n']}" for r in s["task_counts"])
                or "none"
            )
        ]
        if s["executions"]:
            out.append("Executions: " + self.monitor.report())
        out += ["", "Recent audit entries:"]
        out += [
            f"  {fmt(r['ts'])}  {'ok ' if r['allowed'] else 'DENIED'} {r['actor']}: {r['action']}"
            for r in s["audit"]
        ] or ["  (none)"]
        return "\n".join(out)

    def render_html(self):
        s = self.state()

        sessions = s["sessions"]
        audit = s["audit"]
        task_counts = s["task_counts"]

        session_html = "".join(
            f"""
            <div class="project-item">
                <div class="project-icon">◈</div>
                <div class="project-info">
                    <div class="project-name">{html.escape(str(r['goal'][:45]))}</div>
                    <div class="project-status">{html.escape(str(r['status']))}</div>
                </div>
            </div>
            """
            for r in sessions
        ) or '<div class="muted">No projects yet</div>'

        task_html = "".join(
            f'<div class="task-row"><span>{html.escape(str(r["status"]))}</span><span>{r["n"]}</span></div>'
            for r in task_counts
        ) or '<div class="muted">No tasks yet</div>'

        audit_html = "".join(
            f"""
            <div class="activity-row">
                <span class="activity-dot {'green' if r['allowed'] else 'red'}"></span>
                <div>
                    <div class="activity-title">{html.escape(str(r['action']))}</div>
                    <div class="activity-sub">{html.escape(str(r['actor']))}</div>
                </div>
            </div>
            """
            for r in audit
        ) or '<div class="muted">No recent activity</div>'

        return f"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta http-equiv="refresh" content="30">
<title>RAHL | AI Workspace</title>

<style>
* {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}}

body {{
    background: #17191f;
    color: #e4e7ec;
    font-family: Inter, Segoe UI, Arial, sans-serif;
    height: 100vh;
    overflow: hidden;
}}

.app {{
    display: flex;
    height: 100vh;
}}

.sidebar {{
    width: 245px;
    background: #1c1f26;
    border-right: 1px solid #2b2e36;
    padding: 22px 16px;
    display: flex;
    flex-direction: column;
}}

.logo {{
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 35px;
}}

.logo-icon {{
    width: 38px;
    height: 38px;
    border-radius: 12px;
    background: #5269a8;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 20px;
    color: white;
}}

.logo-name {{
    font-size: 20px;
    font-weight: 700;
    letter-spacing: 1px;
}}

.logo-sub {{
    color: #9299a8;
    font-size: 11px;
    margin-top: 3px;
}}

.section-label {{
    color: #777f8f;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.4px;
    margin: 20px 8px 10px;
}}

.nav-item {{
    padding: 12px;
    border-radius: 9px;
    margin-bottom: 5px;
    color: #aab1be;
    display: flex;
    gap: 12px;
    align-items: center;
    font-size: 14px;
    cursor: pointer;
}}

.nav-item:hover {{
    background: #292d36;
    color: white;
}}

.nav-item.active {{
    background: #30394b;
    color: #dce5ff;
}}

.nav-icon {{
    width: 20px;
    text-align: center;
}}

.sidebar-bottom {{
    margin-top: auto;
    border-top: 1px solid #2b2e36;
    padding-top: 15px;
}}

.profile {{
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px;
}}

.avatar {{
    width: 36px;
    height: 36px;
    border-radius: 50%;
    background: #465573;
    display: flex;
    align-items: center;
    justify-content: center;
}}

.main {{
    flex: 1;
    display: flex;
    flex-direction: column;
    min-width: 0;
}}

.topbar {{
    height: 70px;
    border-bottom: 1px solid #2b2e36;
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0 26px;
    background: #1b1e25;
}}

.top-title {{
    font-size: 15px;
    font-weight: 600;
}}

.top-right {{
    display: flex;
    align-items: center;
    gap: 15px;
}}

.status-badge {{
    padding: 7px 12px;
    background: #26352f;
    border: 1px solid #354a40;
    color: #89c6a3;
    border-radius: 20px;
    font-size: 12px;
}}

.workspace {{
    display: flex;
    flex: 1;
    overflow: hidden;
}}

.chat-area {{
    flex: 1;
    display: flex;
    flex-direction: column;
    padding: 30px;
    overflow-y: auto;
}}

.welcome {{
    margin: auto;
    width: 100%;
    max-width: 760px;
    padding-bottom: 50px;
}}

.welcome-icon {{
    width: 55px;
    height: 55px;
    border-radius: 17px;
    background: #30394b;
    color: #c0d0ff;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 25px;
    margin-bottom: 25px;
}}

.welcome h1 {{
    font-size: 34px;
    font-weight: 650;
    margin-bottom: 12px;
}}

.welcome h1 span {{
    color: #8ea5d8;
}}

.welcome-text {{
    color: #9299a8;
    font-size: 15px;
    line-height: 1.7;
    margin-bottom: 32px;
}}

.prompt-box {{
    background: #22252d;
    border: 1px solid #373b46;
    border-radius: 15px;
    padding: 18px;
    transition: border 0.2s;
}}

.prompt-box:hover {{
    border-color: #596b93;
}}

.prompt-box textarea {{
    width: 100%;
    background: transparent;
    border: none;
    outline: none;
    color: #e4e7ec;
    resize: none;
    font-size: 15px;
    font-family: inherit;
    min-height: 80px;
}}

.prompt-box textarea::placeholder {{
    color: #737b89;
}}

.prompt-actions {{
    display: flex;
    justify-content: space-between;
    align-items: center;
}}

.prompt-tools {{
    color: #8e96a5;
    display: flex;
    gap: 18px;
    font-size: 13px;
}}

.send-button {{
    background: #5269a8;
    border: none;
    color: white;
    width: 38px;
    height: 38px;
    border-radius: 10px;
    cursor: pointer;
    font-size: 18px;
}}

.send-button:hover {{
    background: #637bbd;
}}

.quick-actions {{
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 12px;
    margin-top: 18px;
}}

.quick-card {{
    background: #20232a;
    border: 1px solid #2d313a;
    border-radius: 12px;
    padding: 15px;
    cursor: pointer;
    transition: 0.2s;
}}

.quick-card:hover {{
    background: #292d36;
    border-color: #465573;
}}

.quick-card-title {{
    font-size: 13px;
    font-weight: 600;
    margin-bottom: 6px;
}}

.quick-card-desc {{
    font-size: 12px;
    color: #858d9c;
}}

.right-panel {{
    width: 290px;
    border-left: 1px solid #2b2e36;
    background: #1c1f26;
    padding: 23px 18px;
    overflow-y: auto;
}}

.panel-heading {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
}}

.panel-heading h3 {{
    font-size: 14px;
    font-weight: 600;
}}

.small-badge {{
    font-size: 11px;
    color: #9299a8;
    background: #292d36;
    padding: 5px 8px;
    border-radius: 6px;
}}

.agent-card {{
    background: #22252d;
    border: 1px solid #30343e;
    border-radius: 12px;
    padding: 14px;
    margin-bottom: 10px;
}}

.agent-top {{
    display: flex;
    align-items: center;
    gap: 12px;
}}

.agent-icon {{
    width: 36px;
    height: 36px;
    border-radius: 10px;
    background: #30394b;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #a9bce9;
}}

.agent-name {{
    font-size: 13px;
    font-weight: 600;
}}

.agent-description {{
    font-size: 11px;
    color: #858d9c;
    margin-top: 4px;
}}

.agent-status {{
    margin-left: auto;
    font-size: 10px;
    color: #858d9c;
}}

.divider {{
    height: 1px;
    background: #2b2e36;
    margin: 25px 0;
}}

.task-row {{
    display: flex;
    justify-content: space-between;
    padding: 10px 2px;
    color: #aab1be;
    font-size: 13px;
    border-bottom: 1px solid #2b2e36;
}}

.activity-row {{
    display: flex;
    gap: 12px;
    align-items: flex-start;
    margin-bottom: 17px;
}}

.activity-dot {{
    width: 8px;
    height: 8px;
    border-radius: 50%;
    margin-top: 5px;
}}

.green {{
    background: #72b594;
}}

.red {{
    background: #d47a7a;
}}

.activity-title {{
    font-size: 12px;
    color: #d0d4dc;
}}

.activity-sub {{
    font-size: 11px;
    color: #858d9c;
    margin-top: 4px;
}}

.muted {{
    color: #777f8f;
    font-size: 12px;
    padding: 10px 0;
}}

.bottom-bar {{
    border-top: 1px solid #2b2e36;
    background: #1b1e25;
    padding: 12px 25px;
    display: flex;
    align-items: center;
    gap: 20px;
    min-height: 48px;
}}

.bottom-item {{
    font-size: 12px;
    color: #858d9c;
}}

.bottom-item.active {{
    color: #c0d0ff;
}}

@media(max-width:1100px) {{
    .right-panel {{
        width: 240px;
    }}
}}

@media(max-width:850px) {{
    .right-panel {{
        display: none;
    }}
    .sidebar {{
        width: 190px;
    }}
}}

@media(max-width:600px) {{
    .sidebar {{
        width: 65px;
        padding: 15px 8px;
    }}
    .logo-name,.logo-sub,.nav-label,.section-label,.profile-info {{
        display: none;
    }}
    .logo {{
        justify-content: center;
    }}
    .nav-item {{
        justify-content: center;
        padding: 12px 5px;
    }}
    .chat-area {{
        padding: 20px;
    }}
    .welcome h1 {{
        font-size: 26px;
    }}
    .quick-actions {{
        grid-template-columns: 1fr;
    }}
}}
</style>
</head>

<body>
<div class="app">

    <aside class="sidebar">

        <div class="logo">
            <div class="logo-icon">R</div>
            <div>
                <div class="logo-name">RAHL</div>
                <div class="logo-sub">AI DEVELOPMENT</div>
            </div>
        </div>

        <div class="nav-item active">
            <span class="nav-icon">✚</span>
            <span class="nav-label">New Workspace</span>
        </div>

        <div class="section-label">WORKSPACE</div>

        <div class="nav-item">
            <span class="nav-icon">◈</span>
            <span class="nav-label">Projects</span>
        </div>

        <div class="nav-item">
            <span class="nav-icon">⌘</span>
            <span class="nav-label">Agent Teams</span>
        </div>

        <div class="nav-item">
            <span class="nav-icon">▤</span>
            <span class="nav-label">Code Explorer</span>
        </div>

        <div class="nav-item">
            <span class="nav-icon">☷</span>
            <span class="nav-label">Tasks</span>
        </div>

        <div class="section-label">MANAGEMENT</div>

        <div class="nav-item">
            <span class="nav-icon">◷</span>
            <span class="nav-label">History</span>
        </div>

        <div class="nav-item">
            <span class="nav-icon">◉</span>
            <span class="nav-label">Memory</span>
        </div>

        <div class="nav-item">
            <span class="nav-icon">⚙</span>
            <span class="nav-label">Settings</span>
        </div>

        <div class="sidebar-bottom">
            <div class="profile">
                <div class="avatar">R</div>
                <div class="profile-info">
                    <div style="font-size:13px;font-weight:600">RAHL</div>
                    <div style="font-size:11px;color:#858d9c;margin-top:4px">AI Coding System</div>
                </div>
            </div>
        </div>

    </aside>

    <main class="main">

        <header class="topbar">
            <div class="top-title">AI Workspace</div>
            <div class="top-right">
                <div class="status-badge">● System Ready</div>
            </div>
        </header>

        <div class="workspace">

            <section class="chat-area">

                <div class="welcome">

                    <div class="welcome-icon">✦</div>

                    <h1>Welcome to <span>RAHL</span></h1>

                    <p class="welcome-text">
                        Your AI development workspace.
                        Describe what you want to build, and let RAHL
                        coordinate the development process.
                    </p>

                    <div class="prompt-box">
                        <textarea id="goal" placeholder="Describe the application, system or project you want RAHL to build..."></textarea>

                        <div class="prompt-actions">
                            <div class="prompt-tools">
                                <span>＋ Attach files</span>
                                <span>⌘ Tools</span>
                            </div>
                            <button class="send-button" title="Send">↑</button>
                        </div>
                    </div>

                    <div class="quick-actions">

                        <div class="quick-card">
                            <div class="quick-card-title">◈ Build an application</div>
                            <div class="quick-card-desc">Create a new application from scratch</div>
                        </div>

                        <div class="quick-card">
                            <div class="quick-card-title">⌘ Analyze a project</div>
                            <div class="quick-card-desc">Inspect an existing codebase</div>
                        </div>

                        <div class="quick-card">
                            <div class="quick-card-title">⚒ Debug code</div>
                            <div class="quick-card-desc">Find and resolve technical problems</div>
                        </div>

                        <div class="quick-card">
                            <div class="quick-card-title">⬆ Improve a project</div>
                            <div class="quick-card-desc">Upgrade and optimize existing software</div>
                        </div>

                    </div>

                </div>

            </section>

            <aside class="right-panel">

                <div class="panel-heading">
                    <h3>Agent Team</h3>
                    <span class="small-badge">10 Agents</span>
                </div>

                <div class="agent-card">
                    <div class="agent-top">
                        <div class="agent-icon">◈</div>
                        <div>
                            <div class="agent-name">Architect</div>
                            <div class="agent-description">System design</div>
                        </div>
                        <div class="agent-status">Idle</div>
                    </div>
                </div>

                <div class="agent-card">
                    <div class="agent-top">
                        <div class="agent-icon">⌘</div>
                        <div>
                            <div class="agent-name">Coder</div>
                            <div class="agent-description">Code development</div>
                        </div>
                        <div class="agent-status">Idle</div>
                    </div>
                </div>

                <div class="agent-card">
                    <div class="agent-top">
                        <div class="agent-icon">⚒</div>
                        <div>
                            <div class="agent-name">Debugger</div>
                            <div class="agent-description">Problem solving</div>
                        </div>
                        <div class="agent-status">Idle</div>
                    </div>
                </div>

                <div class="agent-card">
                    <div class="agent-top">
                        <div class="agent-icon">✓</div>
                        <div>
                            <div class="agent-name">Tester</div>
                            <div class="agent-description">Testing & QA</div>
                        </div>
                        <div class="agent-status">Idle</div>
                    </div>
                </div>

                <div class="agent-card">
                    <div class="agent-top">
                        <div class="agent-icon">◉</div>
                        <div>
                            <div class="agent-name">Security</div>
                            <div class="agent-description">Security analysis</div>
                        </div>
                        <div class="agent-status">Idle</div>
                    </div>
                </div>

                <div class="agent-card">
                    <div class="agent-top">
                        <div class="agent-icon">⌕</div>
                        <div>
                            <div class="agent-name">Researcher</div>
                            <div class="agent-description">Research & discovery</div>
                        </div>
                        <div class="agent-status">Idle</div>
                    </div>
                </div>

                <div class="agent-card">
                    <div class="agent-top">
                        <div class="agent-icon">▤</div>
                        <div>
                            <div class="agent-name">Code Reviewer</div>
                            <div class="agent-description">Code quality</div>
                        </div>
                        <div class="agent-status">Idle</div>
                    </div>
                </div>

                <div class="agent-card">
                    <div class="agent-top">
                        <div class="agent-icon">✧</div>
                        <div>
                            <div class="agent-name">UI/UX Designer</div>
                            <div class="agent-description">Interface design</div>
                        </div>
                        <div class="agent-status">Idle</div>
                    </div>
                </div>

                <div class="agent-card">
                    <div class="agent-top">
                        <div class="agent-icon">↗</div>
                        <div>
                            <div class="agent-name">Performance</div>
                            <div class="agent-description">Optimization</div>
                        </div>
                        <div class="agent-status">Idle</div>
                    </div>
                </div>

                <div class="agent-card">
                    <div class="agent-top">
                        <div class="agent-icon">◷</div>
                        <div>
                            <div class="agent-name">Memory</div>
                            <div class="agent-description">Project knowledge</div>
                        </div>
                        <div class="agent-status">Idle</div>
                    </div>
                </div>

                <div class="divider"></div>

                <div class="panel-heading">
                    <h3>Task Overview</h3>
                </div>

                {task_html}

                <div class="divider"></div>

                <div class="panel-heading">
                    <h3>Recent Activity</h3>
                </div>

                {audit_html}

                <div class="divider"></div>

                <div class="panel-heading">
                    <h3>Recent Projects</h3>
                </div>

                {session_html}

            </aside>

        </div>

        <footer class="bottom-bar">
            <div class="bottom-item active">◉ Workspace</div>
            <div class="bottom-item">⌘ Agents</div>
            <div class="bottom-item">▤ Logs</div>
            <div class="bottom-item">✓ Tests</div>
            <div class="bottom-item">⌨ Terminal</div>
        </footer>

    </main>

</div>
</body>
</html>
"""

    def serve(self, port=8765, host="127.0.0.1"):
        dash = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path.startswith("/api/state"):
                    body = json.dumps(dash.state(), default=str).encode()
                    ctype = "application/json"
                else:
                    body = dash.render_html().encode()
                    ctype = "text/html; charset=utf-8"

                self.send_response(200)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args):
                pass

        server = HTTPServer((host, port), Handler)
        print(f"Dashboard on http://{host}:{port} (Ctrl+C to stop)")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            server.server_close()
