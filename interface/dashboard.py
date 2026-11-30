"""RAHL modern electric blue and neon green workspace dashboard."""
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
    background: #0B0F14;
    color: #EAF2F8;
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
    background: #101720;
    border-right: 1px solid #263647;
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
    background: linear-gradient(135deg, #00A3FF, #39FF14);
    box-shadow: 0 0 18px rgba(0,163,255,.35);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 20px;
    color: #0B0F14;
    font-weight: 900;
}}

.logo-name {{
    font-size: 20px;
    font-weight: 700;
    letter-spacing: 1px;
}}

.logo-sub {{
    color: #8FA3B8;
    font-size: 11px;
    margin-top: 3px;
}}

.section-label {{
    color: #64798D;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.4px;
    margin: 20px 8px 10px;
}}

.nav-item {{
    padding: 12px;
    border-radius: 9px;
    margin-bottom: 5px;
    color: #8FA3B8;
    display: flex;
    gap: 12px;
    align-items: center;
    font-size: 14px;
    cursor: pointer;
    transition: .2s;
}}

.nav-item:hover {{
    background: #172635;
    color: #00A3FF;
}}

.nav-item.active {{
    background: rgba(0,163,255,.12);
    color: #38BDF8;
    border: 1px solid rgba(0,163,255,.25);
    box-shadow: 0 0 12px rgba(0,163,255,.08);
}}

.nav-icon {{
    width: 20px;
    text-align: center;
}}

.sidebar-bottom {{
    margin-top: auto;
    border-top: 1px solid #263647;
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
    background: #102C3C;
    border: 1px solid #00A3FF;
    box-shadow: 0 0 12px rgba(0,163,255,.2);
    display: flex;
    align-items: center;
    justify-content: center;
    color: #38BDF8;
}}

.main {{
    flex: 1;
    display: flex;
    flex-direction: column;
    min-width: 0;
}}

.topbar {{
    height: 70px;
    border-bottom: 1px solid #263647;
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0 26px;
    background: #101720;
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
    background: rgba(57,255,20,.08);
    border: 1px solid rgba(57,255,20,.25);
    color: #39FF14;
    border-radius: 20px;
    font-size: 12px;
    box-shadow: 0 0 12px rgba(57,255,20,.08);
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
    background: rgba(0,163,255,.12);
    border: 1px solid rgba(0,163,255,.25);
    box-shadow: 0 0 20px rgba(0,163,255,.15);
    color: #38BDF8;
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
    background: linear-gradient(90deg, #00A3FF, #39FF14);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
    filter: drop-shadow(0 0 10px rgba(0,163,255,.18));
}}

.welcome-text {{
    color: #8FA3B8;
    font-size: 15px;
    line-height: 1.7;
    margin-bottom: 32px;
}}

.prompt-box {{
    background: #151F2B;
    border: 1px solid #263647;
    border-radius: 15px;
    padding: 18px;
    transition: .2s;
}}

.prompt-box:hover {{
    border-color: #00A3FF;
    box-shadow: 0 0 18px rgba(0,163,255,.10);
}}

.prompt-box textarea {{
    width: 100%;
    background: transparent;
    border: none;
    outline: none;
    color: #EAF2F8;
    resize: none;
    font-size: 15px;
    font-family: inherit;
    min-height: 80px;
}}

.prompt-box textarea::placeholder {{
    color: #64798D;
}}

.prompt-actions {{
    display: flex;
    justify-content: space-between;
    align-items: center;
}}

.prompt-tools {{
    color: #8FA3B8;
    display: flex;
    gap: 18px;
    font-size: 13px;
}}

.send-button {{
    background: linear-gradient(135deg, #00A3FF, #38BDF8);
    border: none;
    color: #07111A;
    width: 38px;
    height: 38px;
    border-radius: 10px;
    cursor: pointer;
    font-size: 18px;
    font-weight: bold;
    box-shadow: 0 0 16px rgba(0,163,255,.25);
    transition: .2s;
}}

.send-button:hover {{
    background: #39FF14;
    box-shadow: 0 0 20px rgba(57,255,20,.30);
}}

.quick-actions {{
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 12px;
    margin-top: 18px;
}}

.quick-card {{
    background: #151F2B;
    border: 1px solid #263647;
    border-radius: 12px;
    padding: 15px;
    cursor: pointer;
    transition: .2s;
}}

.quick-card:hover {{
    background: #172635;
    border-color: #00A3FF;
    box-shadow: 0 0 15px rgba(0,163,255,.10);
    transform: translateY(-2px);
}}

.quick-card-title {{
    font-size: 13px;
    font-weight: 600;
    margin-bottom: 6px;
    color: #EAF2F8;
}}

.quick-card-desc {{
    font-size: 12px;
    color: #8FA3B8;
}}

.right-panel {{
    width: 290px;
    border-left: 1px solid #263647;
    background: #101720;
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
    color: #38BDF8;
    background: rgba(0,163,255,.08);
    border: 1px solid rgba(0,163,255,.18);
    padding: 5px 8px;
    border-radius: 6px;
}}

.agent-card {{
    background: #151F2B;
    border: 1px solid #263647;
    border-radius: 12px;
    padding: 14px;
    margin-bottom: 10px;
    transition: .2s;
}}

.agent-card:hover {{
    border-color: rgba(0,163,255,.35);
    box-shadow: 0 0 12px rgba(0,163,255,.06);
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
    background: rgba(0,163,255,.10);
    border: 1px solid rgba(0,163,255,.20);
    display: flex;
    align-items: center;
    justify-content: center;
    color: #38BDF8;
}}

.agent-name {{
    font-size: 13px;
    font-weight: 600;
}}

.agent-description {{
    font-size: 11px;
    color: #8FA3B8;
    margin-top: 4px;
}}

.agent-status {{
    margin-left: auto;
    font-size: 10px;
    color: #39FF14;
}}

.divider {{
    height: 1px;
    background: #263647;
    margin: 25px 0;
}}

.task-row {{
    display: flex;
    justify-content: space-between;
    padding: 10px 2px;
    color: #8FA3B8;
    font-size: 13px;
    border-bottom: 1px solid #263647;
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
    background: #39FF14;
    box-shadow: 0 0 10px rgba(57,255,20,.4);
}}

.red {{
    background: #FF5C5C;
    box-shadow: 0 0 10px rgba(255,92,92,.2);
}}

.activity-title {{
    font-size: 12px;
    color: #D0DCE8;
}}

.activity-sub {{
    font-size: 11px;
    color: #8FA3B8;
    margin-top: 4px;
}}

.muted {{
    color: #64798D;
    font-size: 12px;
    padding: 10px 0;
}}

.bottom-bar {{
    border-top: 1px solid #263647;
    background: #101720;
    padding: 12px 25px;
    display: flex;
    align-items: center;
    gap: 20px;
    min-height: 48px;
}}

.bottom-item {{
    font-size: 12px;
    color: #8FA3B8;
    cursor: pointer;
    transition: .2s;
}}

.bottom-item:hover {{
    color: #39FF14;
}}

.bottom-item.active {{
    color: #00A3FF;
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
                    <div style="font-size:11px;color:#8FA3B8;margin-top:4px">AI Coding System</div>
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
