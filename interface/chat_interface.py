"""Command-line chat interface for RAHL."""
import json

from interface.dashboard import Dashboard

HELP = """Commands:
  /help               show this help
  /plan <goal>        show the plan for a goal without running it
  /tools              list available tools
  /tasks              show the current task list
  /memory <query>     search stored memory
  /permissions        show granted permissions
  /grant <perm>       grant a permission (read_files, write_files, run_commands, network, git)
  /dashboard          show the status dashboard
  /history            show recent sessions
  /exit               quit
Anything else is treated as a goal for the agent."""


class ChatInterface:
    def __init__(self, agent, output=print, verbose=True):
        self.agent = agent
        self.out = output
        self.verbose = verbose
        agent.set_event_handler(self._on_event)

    def _on_event(self, kind, data):
        if not self.verbose:
            return
        if kind == "plan":
            self.out("Plan:\n" + "\n".join(f"  {i}. {s}" for i, s in enumerate(data["steps"], 1)))
        elif kind == "tool":
            args = json.dumps(data["args"], default=str)
            self.out(f"[{data['number']}] {data['tool']} {args[:140]}" + (f"\n    # {data['thought']}" if data["thought"] else ""))
        elif kind == "observation":
            text = data["text"].strip().splitlines()
            preview = text[0][:140] if text else ""
            self.out(f"    -> {'ok' if data['ok'] else 'FAILED'}: {preview}")

    def handle(self, line):
        """Process one input line. Returns (text, keep_running)."""
        line = line.strip()
        if not line:
            return "", True
        if not line.startswith("/"):
            r = self.agent.run(line)
            head = "Done." if r.success else "Did not finish."
            return f"\n{head} ({len(r.steps)} tool calls)\n{r.final}", True
        cmd, _, arg = line[1:].partition(" ")
        arg = arg.strip()
        if cmd in ("exit", "quit", "q"):
            return "Bye.", False
        if cmd == "help":
            return HELP, True
        if cmd == "plan":
            if not arg:
                return "Usage: /plan <goal>", True
            steps = self.agent.planner.plan(arg)
            return "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1)), True
        if cmd == "tools":
            return self.agent.registry.describe(), True
        if cmd == "tasks":
            return self.agent.tasks.render() or "(no tasks)", True
        if cmd == "memory":
            return self.agent.memory.recall_text(arg or "project"), True
        if cmd == "permissions":
            return "Granted: " + ", ".join(self.agent.permissions.granted()), True
        if cmd == "grant":
            try:
                self.agent.permissions.grant(arg)
                return f"Granted {arg}.", True
            except ValueError:
                return f"Unknown permission '{arg}'.", True
        if cmd == "dashboard":
            return Dashboard(self.agent.db, self.agent.monitor).render_text(), True
        if cmd == "history":
            rows = self.agent.sessions.list_sessions(10)
            return "\n".join(f"{r['id']}  {r['status']:<8} {r['goal'][:70]}" for r in rows) or "(no sessions)", True
        return f"Unknown command /{cmd}. Try /help.", True

    def run(self):
        self.out("RAHL ready. Type a goal, or /help. (model: "
                 f"{self.agent.router.describe()['models']['default']}, workspace: {self.agent.workspace})")
        while True:
            try:
                line = input("rahl> ")
            except (EOFError, KeyboardInterrupt):
                self.out("")
                break
            try:
                text, keep = self.handle(line)
            except Exception as e:
                text, keep = f"Error: {type(e).__name__}: {e}", True
            if text:
                self.out(text)
            if not keep:
                break
