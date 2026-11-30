"""Top-level Agent: wires every subsystem together and runs goals."""
from pathlib import Path

from brain.model_router import ModelRouter
from coding.code_analyzer import CodeAnalyzer
from coding.code_editor import CodeEditor
from coding.code_generator import CodeGenerator
from coding.code_search import CodeSearch
from coding.project_mapper import ProjectMapper
from config import settings
from config.permissions import Permission
from core.orchestrator import Orchestrator
from core.planner import Planner
from core.task_manager import TaskManager
from debugging.error_analyzer import ErrorAnalyzer
from debugging.fix_engine import FixEngine
from execution.execution_monitor import ExecutionMonitor
from execution.process_manager import ProcessManager
from execution.sandbox import Sandbox
from execution.terminal import Terminal
from memory.memory_manager import MemoryManager
from plugins.plugin_manager import PluginManager
from research.documentation_reader import DocumentationReader
from research.web_researcher import WebResearcher
from security.audit_logger import AuditLogger
from security.permission_manager import PermissionManager
from security.policy_engine import PolicyEngine
from storage.database import Database
from storage.session_store import SessionStore
from testing.test_generator import TestGenerator
from testing.test_runner import TestRunner
from testing.validation_engine import ValidationEngine
from tools.browser_tool import BrowserTool
from tools.filesystem import FileSystemTool
from tools.git_tool import GitTool
from tools.terminal_tool import TerminalTool
from tools.tool_registry import ToolRegistry

R, W, X, N, G = (Permission.READ_FILES, Permission.WRITE_FILES, Permission.RUN_COMMANDS,
                 Permission.NETWORK, Permission.GIT)


class Agent:
    def __init__(self, provider=None, workspace=None, preset=None, plan=True, on_event=None,
                 db=None, project="default", max_steps=None, load_plugins=True):
        self.workspace = Path(workspace or settings.WORKSPACE_DIR)
        self.plan_enabled = plan
        self.on_event = on_event
        self.db = db or Database()
        self.policy = PolicyEngine(self.workspace)
        self.permissions = PermissionManager(preset=preset or settings.PERMISSION_PRESET)
        self.audit = AuditLogger(self.db, settings.AUDIT_LOG_PATH)
        self.sessions = SessionStore(self.db)
        self.router = ModelRouter(provider=provider)
        self.monitor = ExecutionMonitor()
        self.terminal = Terminal(self.policy, self.monitor)
        self.processes = ProcessManager(self.policy)
        self.memory = MemoryManager(self.db, project)
        self.tasks = TaskManager(self.db)
        self.planner = Planner(self.router)
        self.researcher = WebResearcher()
        self.registry = ToolRegistry()
        self._register_tools()
        self.plugins = PluginManager()
        if load_plugins:
            self.plugins.load_all(self.registry, self)
        self.orchestrator = Orchestrator(
            self.router, self.registry, self.permissions, self.policy, self.audit, self.tasks,
            sessions=self.sessions, max_steps=max_steps or settings.MAX_STEPS, on_event=self._emit)
        self.last_result = None

    # ---- events -------------------------------------------------------
    def _emit(self, kind, data):
        if self.on_event:
            self.on_event(kind, data)

    def set_event_handler(self, handler):
        self.on_event = handler

    # ---- tool wiring --------------------------------------------------
    def _register_tools(self):
        reg, pol = self.registry, self.policy
        fs, editor = FileSystemTool(pol), CodeEditor(pol)
        search, analyzer, mapper = CodeSearch(pol), CodeAnalyzer(pol), ProjectMapper(pol)
        term, git = TerminalTool(self.terminal), GitTool(pol)
        browser, sandbox = BrowserTool(self.researcher), Sandbox(pol)
        runner = TestRunner(self.terminal, pol)
        testgen = TestGenerator(pol, self.router)
        validator = ValidationEngine(pol, self.terminal, runner)
        generator = CodeGenerator(self.router, pol)
        fixer = FixEngine(self.router, editor, pol)
        errors, docs = ErrorAnalyzer(), DocumentationReader(pol, self.researcher)
        self.editor, self.runner, self.fixer, self.validator = editor, runner, fixer, validator

        reg.register("read_file", fs.read_file, "Read a text file. Optional line range.",
                     {"path": "file path", "start": "first line (1-based)", "end": "last line"}, ["path"], R)
        reg.register("write_file", fs.write_file, "Create or overwrite a file with the given content.",
                     {"path": "file path", "content": "full file content"}, ["path", "content"], W)
        reg.register("append_file", fs.append_file, "Append text to a file.",
                     {"path": "file path", "content": "text to append"}, ["path", "content"], W)
        reg.register("list_dir", fs.list_dir, "List a directory.",
                     {"path": "directory (default .)", "recursive": "true/false"}, [], R)
        reg.register("make_dir", fs.make_dir, "Create a directory.", {"path": "directory path"}, ["path"], W)
        reg.register("delete_file", fs.delete_file, "Delete a file or empty directory.",
                     {"path": "path", "recursive": "true to delete a non-empty directory"}, ["path"], W)
        reg.register("edit_file", editor.replace,
                     "Replace exact text in a file (must match once unless replace_all). Python edits that break syntax are rejected.",
                     {"path": "file path", "old": "exact text to replace", "new": "replacement text",
                      "replace_all": "true to replace every occurrence"}, ["path", "old", "new"], W)
        reg.register("insert_lines", editor.insert, "Insert text before a 1-based line number.",
                     {"path": "file path", "line": "line number", "text": "text to insert"},
                     ["path", "line", "text"], W)
        reg.register("delete_lines", editor.delete_lines, "Delete an inclusive range of lines.",
                     {"path": "file path", "start": "first line", "end": "last line"}, ["path", "start", "end"], W)
        reg.register("undo_edit", editor.undo, "Restore a file from its latest backup.",
                     {"path": "file path"}, ["path"], W)
        reg.register("search_code", search.grep, "Search file contents for text or a regex.",
                     {"pattern": "text or regex", "path": "dir or file", "regex": "true if pattern is a regex",
                      "glob": "filename filter e.g. *.py"}, ["pattern"], R)
        reg.register("find_symbol", search.find_symbol, "Find where a function/class/variable is defined.",
                     {"name": "symbol name", "path": "dir to search"}, ["name"], R)
        reg.register("analyze_file", analyzer.report, "Static analysis: functions, classes, complexity, syntax.",
                     {"path": "file path"}, ["path"], R)
        reg.register("project_map", mapper.summary, "Overview of the project: files, languages, tree.",
                     {"path": "directory (default .)"}, [], R)
        reg.register("run_command", term.run_command, "Run a shell command in the workspace.",
                     {"command": "shell command", "timeout": "seconds"}, ["command"], X)
        reg.register("run_python_sandboxed", lambda code, timeout=10: sandbox.run_python(code, float(timeout)).to_text(),
                     "Run a Python snippet in an isolated, resource-limited sandbox.",
                     {"code": "python source", "timeout": "seconds"}, ["code"], X)
        reg.register("run_tests", lambda path=".": runner.run(path).to_text(),
                     "Run the test suite (pytest or unittest).", {"path": "test file or dir"}, [], X)
        reg.register("generate_tests", testgen.generate, "Create a test file for a Python module.",
                     {"path": "module path", "use_model": "true to have the model write them"}, ["path"], W)
        reg.register("validate_project", lambda expected_files="", run_tests=False: validator.validate(
                         [f.strip() for f in str(expected_files).split(",") if f.strip()],
                         str(run_tests).lower() in ("true", "1")).to_text(),
                     "Check syntax, that files exist, and optionally run tests.",
                     {"expected_files": "comma-separated paths", "run_tests": "true/false"}, [], R)
        reg.register("diagnose_error", lambda output: errors.analyze(output).to_text(),
                     "Analyse an error/traceback and suggest causes and fixes.",
                     {"output": "error text"}, ["output"], R)
        reg.register("auto_fix", lambda path, error: (lambda r: r.message + ("\n" + r.diff if r.diff else ""))(
                         fixer.auto_fix(path, error)),
                     "Ask the model to repair a file given its error output.",
                     {"path": "file path", "error": "error output"}, ["path", "error"], W)
        reg.register("generate_code", generator.generate, "Have the model write a new file from a spec.",
                     {"spec": "what the code must do", "path": "target file"}, ["spec", "path"], W)
        reg.register("git_status", git.status, "git status.", {}, [], G)
        reg.register("git_diff", git.diff, "git diff.", {"path": "optional file", "staged": "true/false"}, [], G)
        reg.register("git_log", git.log, "Recent commits.", {"n": "count"}, [], G)
        reg.register("git_commit", git.commit, "Stage everything and commit.",
                     {"message": "commit message"}, ["message"], G)
        reg.register("git_init", git.init, "Initialise a git repository.", {}, [], G)
        reg.register("fetch_url", browser.fetch_url, "Download a web page as text.",
                     {"url": "http(s) URL", "max_chars": "limit"}, ["url"], N)
        reg.register("web_search", browser.web_search, "Search the web.",
                     {"query": "search terms", "n": "number of results"}, ["query"], N)
        reg.register("python_doc", docs.python_doc, "Look up Python documentation for a module/function.",
                     {"name": "e.g. os.path.join"}, ["name"], None)
        reg.register("remember", self.memory.remember, "Store a fact for future runs.",
                     {"key": "short name", "value": "the fact"}, ["key", "value"], None)
        reg.register("recall", self.memory.recall_text, "Search stored memory.",
                     {"query": "what to look for"}, ["query"], None)

    # ---- running ------------------------------------------------------
    def make_plan(self, goal):
        steps = self.planner.plan(goal)
        self._emit("plan", {"steps": steps})
        return steps

    def run(self, goal, plan=None):
        use_plan = self.plan_enabled if plan is None else plan
        steps = self.make_plan(goal) if use_plan else []
        if len(steps) <= 1:
            steps = []
        result = self.orchestrator.run(goal, plan_steps=steps, memory_context=self.memory.context_for(goal))
        self.memory.record_run(goal, result.final, result.success)
        self.last_result = result
        return result

    def stop(self):
        self.orchestrator.stop_requested = True
