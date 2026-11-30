"""Permission levels, presets and the command blocklist."""
from enum import Enum


class Permission(str, Enum):
    READ_FILES = "read_files"
    WRITE_FILES = "write_files"
    RUN_COMMANDS = "run_commands"
    NETWORK = "network"
    GIT = "git"


PRESETS = {
    "readonly": {Permission.READ_FILES},
    "standard": {Permission.READ_FILES, Permission.WRITE_FILES,
                 Permission.RUN_COMMANDS, Permission.GIT},
    "full": set(Permission),
}

DEFAULT_PERMISSIONS = PRESETS["readonly"]

# Regexes (case-insensitive) for shell commands the agent may never run.
BLOCKED_COMMAND_PATTERNS = [
    r"\brm\s+(-[a-z]*r[a-z]*f|-[a-z]*f[a-z]*r|-r\s+-f|-f\s+-r)[a-z]*\s+(/|~|\$home|\*|\.\.)",
    r"\bmkfs(\.|\b)",
    r"\bdd\s+if=",
    r":\(\)\s*\{",
    r"\b(shutdown|reboot|halt|poweroff)\b",
    r"\bsudo\b",
    r"(curl|wget)[^|;]*\|\s*(sudo\s+)?(ba|z)?sh\b",
    r">\s*/dev/(sd|nvme|hd)",
    r"\bchmod\s+-R\s+0?777\s+/",
    r"\bkill\s+-9\s+-1\b",
]
