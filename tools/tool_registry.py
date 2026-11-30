"""Register tools and dispatch calls by name."""
from dataclasses import dataclass, field
from typing import Callable, Optional

from config.permissions import Permission


class ToolError(Exception):
    """Raised for bad tool calls (unknown tool, bad arguments)."""


@dataclass
class Tool:
    name: str
    func: Callable
    description: str
    params: dict = field(default_factory=dict)      # arg name -> help text
    required: list = field(default_factory=list)
    permission: Optional[Permission] = None


class ToolRegistry:
    def __init__(self):
        self._tools = {}

    def register(self, name, func, description, params=None, required=None, permission=None):
        self._tools[name] = Tool(name, func, description, dict(params or {}),
                                 list(required or []), permission)
        return self._tools[name]

    def has(self, name):
        return name in self._tools

    def get(self, name):
        if name not in self._tools:
            raise ToolError(f"unknown tool '{name}'. Available: {', '.join(sorted(self._tools))}")
        return self._tools[name]

    def names(self):
        return sorted(self._tools)

    def describe(self):
        lines = []
        for name in self.names():
            t = self._tools[name]
            sig = ", ".join(p + ("*" if p in t.required else "") for p in t.params)
            lines.append(f"- {name}({sig}): {t.description}")
            for p, h in t.params.items():
                if h:
                    lines.append(f"    {p}: {h}")
        lines.append("- complete_step(note): Mark the current plan step as done.")
        return "\n".join(lines)

    def call(self, name, args=None, permissions=None):
        tool = self.get(name)
        args = dict(args or {})
        unknown = set(args) - set(tool.params)
        if unknown:
            raise ToolError(f"{name}: unknown argument(s) {sorted(unknown)}; expected {list(tool.params)}")
        missing = [r for r in tool.required if r not in args]
        if missing:
            raise ToolError(f"{name}: missing required argument(s) {missing}")
        if tool.permission is not None and permissions is not None:
            permissions.require(tool.permission)
        return tool.func(**args)
