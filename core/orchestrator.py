"""Coordinate reasoning, tools, permissions, logging and task tracking."""
import json
import uuid
from dataclasses import dataclass, field

from brain import prompts
from core.context_manager import ContextManager
from core.reasoning import Reasoner
from security.permission_manager import PermissionDenied
from security.policy_engine import PolicyViolation
from tools.tool_registry import ToolError

BUILTIN_COMPLETE_STEP = "complete_step"


@dataclass
class StepRecord:
    number: int
    thought: str
    tool: str
    args: dict
    observation: str
    ok: bool


@dataclass
class RunResult:
    success: bool
    final: str
    session_id: str
    steps: list = field(default_factory=list)
    error: str = ""


class Orchestrator:
    def __init__(self, router, registry, permissions, policy, audit, tasks,
                 sessions=None, max_steps=30, on_event=None):
        self.router = router
        self.registry = registry
        self.permissions = permissions
        self.policy = policy
        self.audit = audit
        self.tasks = tasks
        self.sessions = sessions
        self.max_steps = max_steps
        self.on_event = on_event
        self.reasoner = Reasoner(router)
        self.stop_requested = False

    def emit(self, kind, **data):
        if self.on_event:
            try:
                self.on_event(kind, data)
            except Exception:
                pass

    def execute_tool(self, decision, session_id):
        """Run one tool call. Returns (observation_text, ok)."""
        name, args = decision.tool, decision.args
        if name == BUILTIN_COMPLETE_STEP:
            task = self.tasks.complete_current(str(args.get("note", "")))
            self.tasks.start_next()
            self.audit.log("agent", "complete_step", args, True, session_id)
            return (f"Marked step done: {task.title}" if task else "No active step."), True
        try:
            result = self.registry.call(name, args, self.permissions)
            self.audit.log("agent", f"tool:{name}", json.dumps(args, default=str)[:500], True, session_id)
            return ("" if result is None else str(result)) or "(no output)", True
        except (PermissionDenied, PolicyViolation) as e:
            self.audit.log("agent", f"tool:{name}", f"DENIED: {e}", False, session_id)
            return f"DENIED: {e}", False
        except ToolError as e:
            self.audit.log("agent", f"tool:{name}", f"bad call: {e}", False, session_id)
            return f"ERROR: {e}", False
        except Exception as e:  # tool bugs and runtime errors become observations
            self.audit.log("agent", f"tool:{name}", f"error: {type(e).__name__}: {e}", True, session_id)
            return f"ERROR: {type(e).__name__}: {e}", False

    def run(self, goal, plan_steps=None, session_id=None, memory_context=""):
        if session_id is None:
            session_id = self.sessions.create(goal) if self.sessions else uuid.uuid4().hex[:12]
        self.stop_requested = False
        self.tasks.reset(session_id)
        steps = list(plan_steps or [])
        for s in (steps or [goal]):
            self.tasks.add(s)
        self.tasks.start_next()

        system = prompts.build_system(self.registry.describe(), self.policy.workspace)
        ctx = ContextManager(system, self.router.token_manager)
        first = f"Goal: {goal}"
        if steps:
            first += "\n\nPlan:\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1))
        if memory_context:
            first += f"\n\nRelevant notes from memory:\n{memory_context}"
        ctx.add_user(first)
        self.audit.log("agent", "run_start", goal, True, session_id)

        records, bad_format = [], 0
        for number in range(1, self.max_steps + 1):
            if self.stop_requested:
                return self._finish(session_id, False, "Stopped by user.", records, "stopped")
            try:
                decision = self.reasoner.decide(ctx)
            except Exception as e:
                return self._finish(session_id, False, f"Model call failed: {e}", records, str(e))

            if decision.error:
                bad_format += 1
                ctx.add_assistant(decision.raw)
                ctx.add_user('Invalid reply: ' + decision.error + '. Reply with exactly one JSON object: '
                             '{"thought": "...", "tool": "...", "args": {...}} or {"thought": "...", "final": "..."}.')
                if bad_format >= 3:
                    return self._finish(session_id, False, "The model kept returning invalid replies.",
                                        records, "invalid format")
                continue

            ctx.add_assistant(decision.raw)
            if self.sessions:
                self.sessions.add_message(session_id, "assistant", decision.raw)

            if decision.final is not None:
                self.emit("final", text=decision.final)
                return self._finish(session_id, True, decision.final, records)

            self.emit("tool", number=number, thought=decision.thought, tool=decision.tool, args=decision.args)
            observation, ok = self.execute_tool(decision, session_id)
            records.append(StepRecord(number, decision.thought, decision.tool, decision.args, observation, ok))
            self.emit("observation", number=number, tool=decision.tool, ok=ok, text=observation)
            ctx.add_observation(decision.tool, observation, ok)
            if self.sessions:
                self.sessions.add_message(session_id, "user", observation[:4000])

        return self._finish(session_id, False, f"Reached the step limit ({self.max_steps}) without finishing.",
                            records, "step limit")

    def _finish(self, session_id, success, final, records, error=""):
        self.tasks.finish_all(success, final if success else error)
        if self.sessions:
            self.sessions.set_status(session_id, "done" if success else "failed")
        self.audit.log("agent", "run_end", final[:300], success, session_id)
        return RunResult(success=success, final=final, session_id=session_id, steps=records, error=error)
