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
