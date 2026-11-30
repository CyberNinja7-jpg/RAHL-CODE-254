"""RAHL entry point.

Examples:
  python3 main.py                         interactive chat
  python3 main.py "build a todo CLI"      run one goal and exit
  python3 main.py --demo                  offline demo with a scripted mock model
  python3 main.py --dashboard             status web page on http://127.0.0.1:8765
  python3 main.py --desktop               small desktop window
"""
import argparse
import sys

from brain.response_engine import MockProvider, build_provider
from config import settings
from core.agent import Agent
from interface.chat_interface import ChatInterface
from interface.dashboard import Dashboard
from storage.database import Database

DEMO_SCRIPT = [
    {"steps": ["Write hello.py", "Run it and check the output"]},
    {"thought": "Create the script", "tool": "write_file",
     "args": {"path": "hello.py", "content": "print('Hello from RAHL')\n"}},
    {"thought": "Step done", "tool": "complete_step", "args": {"note": "hello.py written"}},
    {"thought": "Run it", "tool": "run_command", "args": {"command": "python3 hello.py"}},
    {"thought": "Step done", "tool": "complete_step", "args": {"note": "output verified"}},
    {"thought": "Finished", "final": "Created hello.py and ran it; it printed 'Hello from RAHL'."},
]


def parse_args(argv=None):
    p = argparse.ArgumentParser(prog="rahl", description="RAHL autonomous coding agent")
    p.add_argument("goal", nargs="*", help="goal to run (omit for interactive chat)")
    p.add_argument("--provider", help="anthropic | openai | mock (default from .env)")
    p.add_argument("--model", help="model name (default from .env)")
    p.add_argument("--workspace", help="workspace directory")
    p.add_argument("--permissions", choices=["readonly", "standard", "full"], help="permission preset")
    p.add_argument("--no-plan", action="store_true", help="skip the planning step")
    p.add_argument("--quiet", action="store_true", help="do not print each tool call")
    p.add_argument("--demo", action="store_true", help="offline demo using a scripted mock model")
    p.add_argument("--dashboard", action="store_true", help="serve the status dashboard")
    p.add_argument("--desktop", action="store_true", help="open the desktop window")
    p.add_argument("--port", type=int, default=8765)
    return p.parse_args(argv)


def build_agent(args):
    if args.demo:
        return Agent(provider=MockProvider(list(DEMO_SCRIPT)), workspace=args.workspace,
                     preset="standard", plan=True, db=Database(":memory:"))
    if args.model:
        settings.MODEL_NAME = args.model
    provider = build_provider(args.provider)
    return Agent(provider=provider, workspace=args.workspace, preset=args.permissions,
                 plan=not args.no_plan)


def main(argv=None):
    args = parse_args(argv)
    if args.dashboard:
        Dashboard(Database()).serve(port=args.port)
        return 0
    agent = build_agent(args)
    if args.desktop:
        from interface.desktop import DesktopApp
        DesktopApp(agent).run()
        return 0
    chat = ChatInterface(agent, verbose=not args.quiet)
    if args.goal or args.demo:
        goal = " ".join(args.goal) or "Create hello.py that prints a greeting, then run it"
        text, _ = chat.handle(goal)
        print(text)
        return 0
    if not settings.API_KEY and args.provider in (None, "anthropic") and settings.PROVIDER == "anthropic":
        print("Note: no API key found. Add RAHL_API_KEY=... to .env, or try: python3 main.py --demo")
    chat.run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
