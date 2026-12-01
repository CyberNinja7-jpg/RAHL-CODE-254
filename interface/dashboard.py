<<<<<<< HEAD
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
=======
import html


class Dashboard:

    AGENTS = [
        ("Orchestrator", "Coordinates the agent team", "🧠"),
        ("Architect", "Plans software architecture", "🏗️"),
        ("Coder", "Writes and modifies code", "💻"),
        ("Debugger", "Investigates and fixes errors", "🐛"),
        ("Tester", "Tests application functionality", "🧪"),
        ("Security", "Reviews security risks", "🔐"),
        ("Researcher", "Researches technical solutions", "🔎"),
        ("Code Reviewer", "Reviews code quality", "📝"),
        ("UI/UX", "Designs application interfaces", "🎨"),
        ("Performance", "Optimizes application performance", "⚡"),
        ("Memory", "Organizes project knowledge", "🧠"),
    ]

    PAGES = [
        ("dashboard", "Dashboard", "⌂"),
        ("workspace", "Workspace", "▣"),
        ("projects", "Projects", "📁"),
        ("explorer", "Code Explorer", "⌘"),
        ("agents", "Agent Team", "◈"),
        ("tasks", "Task Manager", "☷"),
        ("testing", "Testing Center", "🧪"),
        ("deployment", "Deployment Center", "🚀"),
        ("live", "Live Projects", "🌐"),
        ("logs", "Activity & Logs", "≡"),
        ("memory", "Memory", "🧠"),
        ("security", "Security Center", "🔐"),
        ("performance", "Performance", "⚡"),
        ("integrations", "Integrations", "🔌"),
        ("settings", "Settings", "⚙"),
    ]

    def state(self):
        return {
            "name": "RAHL",
            "status": "UI Prototype",
            "agents": self.AGENTS,
            "pages": self.PAGES,
        }

    def render_text(self):
        return "RAHL AI Development Workspace"

    def render_html(self):

        nav = ""

        for key, label, icon in self.PAGES:

            nav += f"""
            <button class="nav-item"
                    data-page="{key}"
                    onclick="navigate('{key}')">
                <span class="nav-icon">{icon}</span>
                <span>{html.escape(label)}</span>
            </button>
            """

        agent_cards = ""

        for name, description, icon in self.AGENTS:

            agent_cards += f"""
            <div class="agent-card">
                <div class="agent-icon">{icon}</div>
                <div>
                    <h3>{html.escape(name)}</h3>
                    <p>{html.escape(description)}</p>
                    <span class="badge idle">UI PREVIEW</span>
                </div>
            </div>
            """

        return f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">

<title>RAHL AI Studio</title>

<style>

* {{
    margin:0;
    padding:0;
    box-sizing:border-box;
}}

body {{
    background:#080D14;
    color:#E8F2FF;
    font-family:Arial,Helvetica,sans-serif;
}}

:root {{
    --blue:#00A3FF;
    --green:#39FF14;
    --bg:#080D14;
    --panel:#101923;
    --panel2:#131F2D;
    --border:#203447;
    --muted:#8FA6BC;
}}

.layout {{
    display:flex;
    min-height:100vh;
}}

.sidebar {{
    width:250px;
    background:#0B1119;
    border-right:1px solid var(--border);
    padding:22px 14px;
    display:flex;
    flex-direction:column;
    flex-shrink:0;
}}

.logo {{
    display:flex;
    align-items:center;
    gap:12px;
    padding:10px;
    margin-bottom:25px;
}}

.logo-box {{
    width:42px;
    height:42px;
    border-radius:12px;
    display:flex;
    align-items:center;
    justify-content:center;
    font-weight:bold;
    color:white;
    background:linear-gradient(135deg,var(--blue),var(--green));
    box-shadow:0 0 20px #00a3ff33;
}}

.logo h2 {{
    font-size:19px;
}}

.logo small {{
    display:block;
    color:var(--muted);
    margin-top:4px;
}}

.sidebar-title {{
    font-size:11px;
    color:#62778C;
    text-transform:uppercase;
    letter-spacing:1.5px;
    padding:12px;
}}

.nav-item {{
    display:flex;
    gap:12px;
    align-items:center;
    padding:12px;
    width:100%;
    background:transparent;
    color:#A9BDCF;
    border:none;
    border-radius:9px;
    text-align:left;
    cursor:pointer;
    margin-bottom:3px;
    font-size:14px;
    transition:.2s;
}}

.nav-item:hover {{
    background:#142333;
    color:white;
}}

.nav-item.active {{
    background:linear-gradient(90deg,#003858,#122C37);
    border:1px solid #00A3FF55;
    color:var(--blue);
    box-shadow:0 0 15px #00a3ff12;
}}

.nav-icon {{
    width:24px;
    text-align:center;
}}

.sidebar-bottom {{
    margin-top:auto;
    padding:15px 10px;
}}

.system-card {{
    background:#101923;
    border:1px solid var(--border);
    border-radius:12px;
    padding:15px;
}}

.system-card p {{
    color:var(--muted);
    font-size:12px;
    margin-top:8px;
}}

.green-dot {{
    width:8px;
    height:8px;
    border-radius:50%;
    background:var(--green);
    display:inline-block;
    box-shadow:0 0 10px var(--green);
}}

.main {{
    flex:1;
    min-width:0;
}}

.topbar {{
    height:72px;
    border-bottom:1px solid var(--border);
    display:flex;
    justify-content:space-between;
    align-items:center;
    padding:0 28px;
    background:#0B1119;
}}

.topbar-left {{
    display:flex;
    align-items:center;
    gap:12px;
}}

.topbar h3 {{
    font-size:16px;
}}

.topbar-right {{
    display:flex;
    gap:10px;
    align-items:center;
}}

.top-button {{
    background:#122131;
    border:1px solid var(--border);
    color:#DCEBFA;
    padding:10px 14px;
    border-radius:8px;
    cursor:pointer;
}}

.top-button:hover {{
    border-color:var(--blue);
}}

.content {{
    padding:30px;
    max-width:1700px;
    margin:auto;
}}

.page-header {{
    display:flex;
    justify-content:space-between;
    align-items:center;
    gap:15px;
    flex-wrap:wrap;
    margin-bottom:28px;
}}

.page-header h1 {{
    font-size:27px;
}}

.page-header p {{
    color:var(--muted);
    margin-top:8px;
    font-size:14px;
}}

.primary-button {{
    background:linear-gradient(90deg,var(--blue),#00D9FF);
    color:#06111B;
    border:none;
    padding:13px 18px;
    border-radius:9px;
    font-weight:bold;
    cursor:pointer;
    box-shadow:0 0 18px #00a3ff25;
}}

.primary-button:hover {{
    box-shadow:0 0 25px #00a3ff55;
}}

.green-button {{
    background:linear-gradient(90deg,#39FF14,#00E676);
    color:#07120B;
    border:none;
    padding:13px 18px;
    border-radius:9px;
    font-weight:bold;
    cursor:pointer;
}}

.grid {{
    display:grid;
    gap:20px;
}}

.stats-grid {{
    grid-template-columns:repeat(4,minmax(0,1fr));
    margin-bottom:25px;
}}

.card {{
    background:var(--panel);
    border:1px solid var(--border);
    border-radius:14px;
    padding:22px;
    transition:.2s;
}}

.card:hover {{
    border-color:#00A3FF55;
}}

.stat-label {{
    color:var(--muted);
    font-size:13px;
}}

.stat-number {{
    font-size:30px;
    margin-top:15px;
}}

.blue {{
    color:var(--blue);
}}

.green {{
    color:var(--green);
}}

.section {{
    margin-top:28px;
}}

.section-heading {{
    display:flex;
    justify-content:space-between;
    align-items:center;
    margin-bottom:18px;
    gap:15px;
}}

.section-heading h2 {{
    font-size:18px;
}}

.section-heading span {{
    color:var(--muted);
    font-size:13px;
}}

.two-grid {{
    grid-template-columns:2fr 1fr;
}}

.three-grid {{
    grid-template-columns:repeat(3,minmax(0,1fr));
}}

.agent-grid {{
    grid-template-columns:repeat(3,minmax(0,1fr));
}}

.agent-card {{
    display:flex;
    gap:15px;
    align-items:flex-start;
    background:var(--panel);
    border:1px solid var(--border);
    border-radius:13px;
    padding:18px;
    transition:.2s;
}}

.agent-card:hover {{
    border-color:var(--blue);
    transform:translateY(-2px);
}}

.agent-icon {{
    width:45px;
    height:45px;
    background:#142536;
    border:1px solid #203447;
    border-radius:12px;
    display:flex;
    align-items:center;
    justify-content:center;
    font-size:20px;
    flex-shrink:0;
}}

.agent-card h3 {{
    font-size:15px;
}}

.agent-card p {{
    color:var(--muted);
    font-size:12px;
    line-height:1.6;
    margin:8px 0;
}}

.badge {{
    display:inline-block;
    font-size:10px;
    padding:6px 8px;
    border-radius:20px;
}}

.idle {{
    background:#132333;
    color:var(--blue);
    border:1px solid #00a3ff33;
}}

.project-card {{
    background:var(--panel);
    border:1px solid var(--border);
    border-radius:14px;
    overflow:hidden;
}}

.project-preview {{
    height:140px;
    background:linear-gradient(135deg,#0D263B,#0C1521,#14302B);
    display:flex;
    align-items:center;
    justify-content:center;
    font-size:35px;
}}

.project-body {{
    padding:18px;
}}

.project-body p {{
    color:var(--muted);
    font-size:13px;
    margin-top:10px;
    line-height:1.6;
}}

.table {{
    width:100%;
    border-collapse:collapse;
}}

.table th,
.table td {{
    padding:15px;
    border-bottom:1px solid var(--border);
    text-align:left;
    font-size:13px;
}}

.table th {{
    color:var(--muted);
    font-weight:normal;
}}

.table td {{
    color:#D7E6F5;
}}

.activity-item {{
    display:flex;
    gap:15px;
    padding:16px 0;
    border-bottom:1px solid var(--border);
}}

.activity-icon {{
    width:35px;
    height:35px;
    background:#142333;
    border-radius:10px;
    display:flex;
    align-items:center;
    justify-content:center;
}}

.activity-item p {{
    font-size:13px;
    line-height:1.6;
}}

.activity-item small {{
    display:block;
    color:var(--muted);
    margin-top:6px;
}}

.workspace-box {{
    background:#101923;
    border:1px solid var(--border);
    border-radius:15px;
    padding:30px;
    min-height:400px;
}}

.prompt-box {{
    width:100%;
    background:#080D14;
    border:1px solid #263E54;
    border-radius:12px;
    padding:20px;
    margin-top:20px;
}}

.prompt-box textarea {{
    width:100%;
    min-height:130px;
    background:transparent;
    border:none;
    outline:none;
    resize:vertical;
    color:white;
    font-size:15px;
}}

.prompt-box textarea::placeholder {{
    color:#62778C;
}}

.prompt-actions {{
    display:flex;
    justify-content:space-between;
    align-items:center;
    gap:10px;
    flex-wrap:wrap;
}}

.quick-action {{
    background:#122131;
    border:1px solid var(--border);
    color:#DCEBFA;
    border-radius:10px;
    padding:16px;
    cursor:pointer;
    text-align:left;
    font-size:13px;
}}

.quick-action:hover {{
    border-color:var(--blue);
    color:var(--blue);
}}

.placeholder {{
    background:#101923;
    border:1px dashed #294257;
    border-radius:14px;
    padding:30px;
    text-align:center;
    color:var(--muted);
    line-height:1.8;
}}

.placeholder h2 {{
    color:#E8F2FF;
    margin-bottom:12px;
}}

.search {{
    background:#101923;
    border:1px solid var(--border);
    color:white;
    padding:12px;
    border-radius:9px;
    width:100%;
    outline:none;
}}

.search:focus {{
    border-color:var(--blue);
}}

.progress {{
    background:#1A2A38;
    height:7px;
    border-radius:20px;
    overflow:hidden;
    margin-top:15px;
}}

.progress-bar {{
    height:100%;
    background:linear-gradient(90deg,var(--blue),var(--green));
    width:0%;
}}

.terminal {{
    background:#060A10;
    border:1px solid var(--border);
    border-radius:12px;
    padding:20px;
    color:#39FF14;
    font-family:monospace;
    min-height:200px;
    line-height:1.8;
}}

.terminal-title {{
    color:#8FA6BC;
    margin-bottom:12px;
}}

.hidden {{
    display:none;
}}

.footer {{
    color:#62778C;
    font-size:12px;
    padding:25px;
    text-align:center;
}}

@media(max-width:1200px) {{
    .stats-grid {{
        grid-template-columns:repeat(2,minmax(0,1fr));
    }}

    .agent-grid,
    .three-grid {{
        grid-template-columns:repeat(2,minmax(0,1fr));
    }}
}}

@media(max-width:850px) {{
    .sidebar {{
        width:75px;
        padding:15px 8px;
    }}

    .logo h2,
    .logo small,
    .nav-item span:not(.nav-icon),
    .sidebar-title,
    .sidebar-bottom {{
        display:none;
    }}

    .logo {{
        justify-content:center;
    }}

    .nav-item {{
        justify-content:center;
    }}

    .two-grid {{
        grid-template-columns:1fr;
    }}

    .content {{
        padding:20px;
    }}
}}

@media(max-width:600px) {{
    .stats-grid,
    .agent-grid,
    .three-grid {{
        grid-template-columns:1fr;
    }}

    .topbar {{
        padding:0 15px;
    }}

    .content {{
        padding:15px;
    }}
}}

</style>
</head>

<body>

<div class="layout">

    <aside class="sidebar">

        <div class="logo">
            <div class="logo-box">R</div>
            <div>
                <h2>RAHL</h2>
                <small>AI Development Studio</small>
            </div>
        </div>

        <div class="sidebar-title">Main Workspace</div>

        {nav}

        <div class="sidebar-bottom">
            <div class="system-card">
                <span class="green-dot"></span>
                <strong style="margin-left:8px;font-size:12px">
                    UI Prototype
                </strong>
                <p>Interface preview mode</p>
            </div>
        </div>

    </aside>

    <main class="main">

        <header class="topbar">

            <div class="topbar-left">
                <h3 id="top-title">RAHL Dashboard</h3>
            </div>

            <div class="topbar-right">

                <button class="top-button"
                        onclick="navigate('settings')">
                    ⚙
                </button>

                <button class="top-button">
                    ◉
                </button>

            </div>

        </header>

        <div class="content" id="page-content"></div>

        <div class="footer">
            RAHL AI Studio · UI Prototype · Backend not connected
        </div>

    </main>

</div>

<script>

const pageTitles = {{
    dashboard:"Dashboard",
    workspace:"Workspace",
    projects:"Projects",
    explorer:"Code Explorer",
    agents:"Agent Team",
    tasks:"Task Manager",
    testing:"Testing Center",
    deployment:"Deployment Center",
    live:"Live Projects",
    logs:"Activity & Logs",
    memory:"Memory",
    security:"Security Center",
    performance:"Performance",
    integrations:"Integrations",
    settings:"Settings"
}};

function navigate(page) {{

    document.querySelectorAll(".nav-item").forEach(item => {{
        item.classList.remove("active");
    }});

    const active = document.querySelector(
        '[data-page="' + page + '"]'
    );

    if(active) active.classList.add("active");

    document.getElementById("top-title").innerText =
        "RAHL · " + pageTitles[page];

    renderPage(page);

    window.location.hash = page;
}}

function renderPage(page) {{

    const content = document.getElementById("page-content");

    if(page === "dashboard") {{
        content.innerHTML = dashboardPage();
    }}
    else if(page === "workspace") {{
        content.innerHTML = workspacePage();
    }}
    else if(page === "agents") {{
        content.innerHTML = agentsPage();
    }}
    else {{
        content.innerHTML = genericPage(page);
    }}
}}

function dashboardPage() {{

    return `
    <div class="page-header">
        <div>
            <h1>Welcome to RAHL ⚡</h1>
            <p>Your AI-powered software development studio.</p>
        </div>

        <button class="primary-button"
                onclick="navigate('workspace')">
            + New Workspace
        </button>
    </div>

    <div class="grid stats-grid">

        <div class="card">
            <div class="stat-label">Projects</div>
            <div class="stat-number blue">--</div>
        </div>

        <div class="card">
            <div class="stat-label">Agents</div>
            <div class="stat-number green">11</div>
        </div>

        <div class="card">
            <div class="stat-label">Tasks</div>
            <div class="stat-number blue">--</div>
        </div>

        <div class="card">
            <div class="stat-label">Live Applications</div>
            <div class="stat-number green">--</div>
        </div>

    </div>

    <div class="grid two-grid">

        <div class="card">

            <div class="section-heading">
                <h2>Start Building</h2>
            </div>

            <div class="workspace-box">

                <h2>What do you want RAHL to build?</h2>

                <p style="color:#8FA6BC;margin-top:10px">
                    Describe an application, feature or project.
                </p>

                <div class="prompt-box">

                    <textarea
                        placeholder="Describe what you want RAHL to create..."
                    ></textarea>

                    <div class="prompt-actions">

                        <button class="top-button">
                            + Attach Files
                        </button>

                        <button class="primary-button">
                            ▶ Start Building
                        </button>

                    </div>

                </div>

            </div>

        </div>

        <div class="card">

            <div class="section-heading">
                <h2>Quick Actions</h2>
            </div>

            <div class="grid">

                <button class="quick-action"
                        onclick="navigate('projects')">
                    📁 &nbsp; View Projects
                </button>

                <button class="quick-action"
                        onclick="navigate('agents')">
                    ◈ &nbsp; Agent Team
                </button>

                <button class="quick-action"
                        onclick="navigate('testing')">
                    🧪 &nbsp; Testing Center
                </button>

            </div>

        </div>

    </div>

    <div class="section">

        <div class="section-heading">
            <h2>Agent Team</h2>
            <span>11 agents · Preview</span>
        </div>

        <div class="grid three-grid">
            ${{agentMiniCards()}}
        </div>

    </div>

    <div class="section">

        <div class="section-heading">
            <h2>Recent Activity</h2>
        </div>

        <div class="card">

            <div class="activity-item">
                <div class="activity-icon">⚡</div>
                <div>
                    <p>RAHL interface prototype is ready for exploration.</p>
                    <small>UI preview</small>
                </div>
            </div>

            <div class="activity-item">
                <div class="activity-icon">🎨</div>
                <div>
                    <p>Electric blue and neon green theme enabled.</p>
                    <small>Design system</small>
                </div>
            </div>

        </div>

    </div>
    `;
}}

function workspacePage() {{

    return `
    <div class="page-header">

        <div>
            <h1>Workspace</h1>
            <p>AI-powered application development environment.</p>
        </div>

    </div>

    <div class="workspace-box">

        <h2>What are we building today?</h2>

        <p style="color:#8FA6BC;margin-top:10px">
            Describe your project or coding task.
        </p>

        <div class="prompt-box">

            <textarea id="workspace-prompt"
                placeholder="Describe your application, feature or coding task..."></textarea>

            <div class="prompt-actions">

                <div>
                    <button class="top-button">
                        + Files
                    </button>

                    <button class="top-button">
                        Tools
                    </button>
                </div>

                <button class="primary-button">
                    ▶ Start
                </button>

            </div>

        </div>

        <div class="section">

            <div class="section-heading">
                <h2>Quick Actions</h2>
            </div>

            <div class="grid three-grid">

                <button class="quick-action">
                    🏗️ Build Application
                </button>

                <button class="quick-action">
                    🐛 Debug Code
                </button>

                <button class="quick-action">
                    🧪 Run Tests
                </button>

                <button class="quick-action">
                    🎨 Design Interface
                </button>

                <button class="quick-action">
                    🔐 Security Review
                </button>

                <button class="quick-action">
                    🚀 Prepare Deployment
                </button>

            </div>

        </div>

    </div>

    <div class="section">

        <div class="section-heading">
            <h2>Development Panels</h2>
        </div>

        <div class="grid three-grid">

            <button class="quick-action"
                    onclick="navigate('explorer')">
                📁 Code Explorer
            </button>

            <button class="quick-action"
                    onclick="navigate('testing')">
                🧪 Testing
            </button>

            <button class="quick-action"
                    onclick="navigate('logs')">
                📜 Logs
            </button>

            <button class="quick-action"
                    onclick="navigate('deployment')">
                🚀 Deployment
            </button>

            <button class="quick-action"
                    onclick="navigate('agents')">
                ◈ Agents
            </button>

            <button class="quick-action"
                    onclick="navigate('tasks')">
                ☷ Tasks
            </button>

        </div>

    </div>
    `;
}}

function agentMiniCards() {{

    const agents = [
        ["Orchestrator","🧠"],
        ["Architect","🏗️"],
        ["Coder","💻"],
        ["Debugger","🐛"],
        ["Tester","🧪"],
        ["Security","🔐"]
    ];

    return agents.map(agent => `
        <div class="agent-card">
            <div class="agent-icon">${{agent[1]}}</div>
            <div>
                <h3>${{agent[0]}}</h3>
                <p>Agent UI preview</p>
                <span class="badge idle">PREVIEW</span>
            </div>
        </div>
    `).join("");
}}

function agentsPage() {{

    const agents = [
        ["Orchestrator","Coordinates the team","🧠"],
        ["Architect","Plans application architecture","🏗️"],
        ["Coder","Writes application code","💻"],
        ["Debugger","Investigates errors","🐛"],
        ["Tester","Tests applications","🧪"],
        ["Security","Security analysis","🔐"],
        ["Researcher","Technical research","🔎"],
        ["Code Reviewer","Reviews code quality","📝"],
        ["UI/UX","Designs interfaces","🎨"],
        ["Performance","Performance optimization","⚡"],
        ["Memory","Project knowledge","🧠"]
    ];

    return `
    <div class="page-header">
        <div>
            <h1>Agent Team</h1>
            <p>Explore RAHL's proposed AI agent team.</p>
        </div>
    </div>

    <div class="grid agent-grid">

        ${{agents.map(agent => `
            <div class="agent-card">

                <div class="agent-icon">${{agent[2]}}</div>

                <div>
                    <h3>${{agent[0]}}</h3>
                    <p>${{agent[1]}}</p>
                    <span class="badge idle">UI PREVIEW</span>
                </div>

            </div>
        `).join("")}}

    </div>
    `;
}}

function genericPage(page) {{

    const content = {{

        projects: `
            <div class="placeholder">
                <h2>📁 Project Manager</h2>
                Project cards, project search, filters,
                project details and project actions
                will be designed here.
            </div>
        `,

        explorer: `
            <div class="placeholder">
                <h2>⌘ Code Explorer</h2>
                File tree, folders, code navigation,
                file preview and search.
            </div>
        `,

        tasks: `
            <div class="placeholder">
                <h2>☷ Task Manager</h2>
                Queued tasks, in-progress tasks,
                review and completed task boards.
            </div>
        `,

        testing: `
            <div class="placeholder">
                <h2>🧪 Testing Center</h2>
                Test results, test history,
                test categories and quality indicators.
            </div>
        `,

        deployment: `
            <div class="placeholder">
                <h2>🚀 Deployment Center</h2>
                Deployment cards, build status,
                deployment history and hosting controls.
            </div>
        `,

        live: `
            <div class="placeholder">
                <h2>🌐 Live Projects</h2>
                Published applications, live URLs,
                preview cards and project links.
            </div>
        `,

        logs: `
            <div class="placeholder">
                <h2>📜 Activity & Logs</h2>
                Activity timelines, agent logs,
                build history and errors.
            </div>
        `,

        memory: `
            <div class="placeholder">
                <h2>🧠 Memory</h2>
                Project memories, knowledge,
                stored experiences and search.
            </div>
        `,

        security: `
            <div class="placeholder">
                <h2>🔐 Security Center</h2>
                Security reports, vulnerabilities,
                alerts and risk indicators.
            </div>
        `,

        performance: `
            <div class="placeholder">
                <h2>⚡ Performance</h2>
                Performance indicators,
                optimization reports and metrics.
            </div>
        `,

        integrations: `
            <div class="placeholder">
                <h2>🔌 Integrations</h2>
                Integration cards, service connections
                and external tools.
            </div>
        `,

        settings: `
            <div class="placeholder">
                <h2>⚙️ Settings</h2>
                Workspace, editor, appearance,
                preferences and configuration UI.
            </div>
        `

    }};

    return `
    <div class="page-header">
        <div>
            <h1>${{pageTitles[page]}}</h1>
            <p>RAHL interface preview.</p>
        </div>
    </div>

    ${{content[page] || ""}}
    `;
}}

const initialPage = window.location.hash.replace("#","");

navigate(
    pageTitles[initialPage]
        ? initialPage
        : "dashboard"
);

</script>

</body>
</html>
"""

    def serve(self):
        from http.server import HTTPServer, BaseHTTPRequestHandler

        dashboard = self

        class Handler(BaseHTTPRequestHandler):

            def do_GET(self):

                body = dashboard.render_html().encode("utf-8")

                self.send_response(200)
                self.send_header(
                    "Content-Type",
                    "text/html; charset=utf-8"
                )
                self.send_header(
                    "Content-Length",
                    str(len(body))
                )
                self.end_headers()

>>>>>>> 77e69b8b598dde4fbf7208e24cf1d16f445d645e
                self.wfile.write(body)

            def log_message(self, *args):
                pass

<<<<<<< HEAD
        server = HTTPServer((host, port), Handler)
        print(f"Dashboard on http://{host}:{port}  (Ctrl+C to stop)")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            server.server_close()
=======
        server = HTTPServer(("127.0.0.1", 8080), Handler)

        print("RAHL UI running at http://127.0.0.1:8080")

        server.serve_forever()
>>>>>>> 77e69b8b598dde4fbf7208e24cf1d16f445d645e
