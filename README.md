<<<<<<< HEAD
=======
<<<<<<< HEAD
>>>>>>> de3e2e08183673b7df55545a31f9680fded6200f
# RAHL — autonomous software-engineering agent (stdlib Python, 3.9+)

RAHL plans, writes, runs, tests, repairs, reviews and (with approval) deploys code inside a workspace folder. Work is done by role-restricted agents coordinated by an orchestrator, and **"done" is decided by recorded evidence, not by what a model says.**

## Quick start
    python3 main.py --demo                 # scripted single-agent demo (no API key)
    python3 main.py --demo-build           # scripted multi-agent build/test/repair/review demo
    python3 main.py "task"                 # interactive/one-shot with a real model (set RAHL_API_KEY in .env)
    python3 main.py --build "goal"         # full multi-agent workflow
    python3 main.py --deploy               # gated deploy (needs RAHL_DEPLOY_COMMAND + approval)
<<<<<<< HEAD
    python3 main.py --dashboard            # RAHL Studio web UI on http://127.0.0.1:8765 (live data, can start builds)
    python3 main.py --desktop
=======
    python3 main.py --dashboard | --desktop
>>>>>>> de3e2e08183673b7df55545a31f9680fded6200f
    python3 -W error::ResourceWarning -m unittest discover -s tests -t .   # 100 tests

Chat commands: /build /deploy /resume /agents /index (and the existing ones).

## How a build runs
analyze → plan → build → verify → repair → review_fix → finalize. Agents: architect, coder, debugger, tester, security, researcher, reviewer, UI/UX, performance, memory. They talk only through the coordinator (message bus), run in parallel when the task DAG allows, but never two editors at once. Failures are retried, then reassigned (coder↔debugger). Checkpoints in SQLite allow pause / resume / cancel / crash recovery.

<<<<<<< HEAD
## RAHL Studio (web dashboard)
`interface/ui/` holds the UI (15 pages: Dashboard, Workspace, Projects, Code Explorer, Agent Team, Tasks, Testing Center, Deployment, Logs, Memory, Security, Performance, Integrations, Settings). Every page reads `/api/state`, which is built from the real database: workflows, agent runs, task states, recorded test runs, audit trail, executed commands, index, memories. Nothing is simulated.
- `python3 main.py --dashboard` attaches an agent, so the Workspace page can start and cancel a multi-agent build. Loopback only; POSTs need an `X-RAHL` header.
- `api/index.py` + `vercel.json` serve the same UI read-only as a serverless function (no agent, no builds, and the database is empty on a fresh instance). That deployment path is untested.
- Live Projects and hosting are not connected: RAHL only runs your deploy command.

=======
>>>>>>> de3e2e08183673b7df55545a31f9680fded6200f
## Evidence rules
- Tests count only when actually executed (pytest/unittest/go/npm). Zero tests = `not_run`, never pass.
- Tester claims without a recorded run, and coder/debugger "completions" with no file change, are rejected.
- Code changed after a review/security audit → that stage is repeated; if it can't complete it is reported as stale, and the verdict is not plain COMPLETE.
- Deploy: command from `RAHL_DEPLOY_COMMAND` only, needs the `deploy` permission AND explicit approval (auto-approve never covers it); incomplete work is never deployed.

## Safety model — read this
Commands run with a scrubbed environment, rlimits, timeouts, secret-file protection and a policy filter. The filter is regex/tokenizer based and is **not a hard sandbox**. Isolation backends: `bwrap` (isolates filesystem + network), `namespace` (network only), `rlimit` (limits only). **Use a container/VM for untrusted goals.**

## Honest limits
- Tested only with scripted models; no real-model run was possible in the build environment.
- Filesystem isolation needs bubblewrap (was not available when tested).
- Non-Python parsing is regex-approximate (no tree-sitter). Index retrieval gives compact context but ranked slightly below plain grep on a small 16-query benchmark.
- NOT implemented: browser, Android and desktop UI automation (needs Playwright/ADB; not testable here). Accessibility checks are static HTML only.
- Research stage is skipped without network permission.

## Layout
<<<<<<< HEAD
main.py · api/ (serverless dashboard entry) · interface/ui/ (web UI) · config/ · core/ (orchestrator, workflow, task_manager, checkpoint, loop_guard) · agents/ (base, bus, roles = registry only, specialist, coordinator, memory_agent; team/ = one file per agent: architect, coder, debugger, tester, security, research, reviewer, ui_ux, performance, memory) · brain/ · coding/ (parsers, project_index) · execution/ · debugging/ · testing/ (test_lab, accessibility, runner, generator) · memory/ · tools/ · research/ · interface/ · security/ · storage/ · plugins/ · workspace/ · tests/
=======
main.py · config/ · core/ (orchestrator, workflow, task_manager, checkpoint, loop_guard) · agents/ (base, bus, roles = registry only, specialist, coordinator, memory_agent; team/ = one file per agent: architect, coder, debugger, tester, security, research, reviewer, ui_ux, performance, memory) · brain/ · coding/ (parsers, project_index) · execution/ · debugging/ · testing/ (test_lab, accessibility, runner, generator) · memory/ · tools/ · research/ · interface/ · security/ · storage/ · plugins/ · workspace/ · tests/
=======
# RAHL

An autonomous coding agent. It plans a goal, then loops: ask the model for one action, run it
through a permission and policy check, observe the result, repeat until done. Standard library only.

## Quick start

    # edit .env and set RAHL_API_KEY (Anthropic by default)
    python3 main.py --demo              # offline demo with a scripted mock model
    python3 main.py                     # interactive chat
    python3 main.py "write a fizzbuzz script and run it"
    python3 main.py --dashboard         # status page at http://127.0.0.1:8765
    python3 -m unittest discover -s tests -t .

## Models

Set in `.env`: `RAHL_PROVIDER=anthropic` (default) or `openai` for any OpenAI-compatible server
(OpenAI, Ollama, LM Studio via `RAHL_API_BASE_URL`). `RAHL_MODEL`, `RAHL_PLAN_MODEL`, `RAHL_FAST_MODEL`
choose models per task kind (see `brain/model_router.py`).

## Safety model

- All file paths are confined to `workspace/` (`security/policy_engine.py`).
- Dangerous shell commands are blocked by regex (`config/permissions.py`).
- Tools need permissions: presets `readonly`, `standard` (default: read, write, run, git), `full` (adds network).
  Set `RAHL_PERMISSIONS` or `--permissions`. The shell is NOT a hard sandbox: for untrusted goals,
  run RAHL in a container or VM.
- Every tool call is written to the audit log (`audit` table and `audit.log`).

## Layout

| Folder | Role |
|---|---|
| `core/` | Agent, planner, reasoning, orchestrator loop, tasks, context |
| `brain/` | Providers (Anthropic, OpenAI-compatible, mock), router, prompts, token budgets |
| `coding/` | Generate, edit (with backups and syntax guard), analyse, search, map projects |
| `execution/` | Terminal, sandbox, background processes, monitor |
| `debugging/` | Traceback parser, error analyser, model-assisted fixes |
| `testing/` | Test runner (pytest or unittest), test generator, validation |
| `memory/` | Project facts, vector recall (hashed embeddings), knowledge base |
| `tools/` | Tool registry plus filesystem, terminal, git, browser tools |
| `research/` | Web search/fetch, doc reader, source ranking |
| `interface/` | CLI chat, dashboard, desktop window |
| `plugins/` | Drop `*.py` with `register(registry, agent)` into `plugins/installed/` |
>>>>>>> 77e69b8b598dde4fbf7208e24cf1d16f445d645e
>>>>>>> de3e2e08183673b7df55545a31f9680fded6200f
