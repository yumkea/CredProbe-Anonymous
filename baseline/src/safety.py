"""Safety checker module: performs AST-level security validation on LLM-generated Python scripts."""

from __future__ import annotations

import ast


class ScriptSafetyError(Exception):
    """Raised when a script fails safety validation."""


SAFE_MODULES = frozenset(
    {
        "json",
        "re",
        "sys",
        "socket",
        "ssl",
        "ipaddress",
        "urllib",
        "urllib.parse",
        "urllib.request",
        "http",
        "http.client",
        "base64",
        "hashlib",
        # Third-party libraries required for real credential validation
        "psycopg2",
        "pymysql",
        "pymongo",
        "redis",
        "requests",
    }
)

BANNED_CALLS = frozenset(
    {
        "exec",
        "eval",
        "compile",
        "open",
        "input",
        "breakpoint",
        "__import__",
    }
)

BANNED_ATTRS = frozenset(
    {
        "system",
        "popen",
        "Popen",
        "run",
        "call",
        "check_call",
        "check_output",
        "remove",
        "unlink",
        "rmdir",
        "rmtree",
        "rename",
        "replace",
        "chmod",
        "chown",
        "kill",
        "fork",
        "spawn",
        "write_text",
        "write_bytes",
    }
)


def validate_script(code: str) -> None:
    """Validate code for safety; raises ScriptSafetyError if validation fails."""
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        raise ScriptSafetyError(f"Syntax error: {exc}") from exc

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name not in SAFE_MODULES:
                    raise ScriptSafetyError(f"Forbidden import: {alias.name}")

        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            if module not in SAFE_MODULES:
                raise ScriptSafetyError(f"Forbidden import-from: {module}")

        elif isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Name) and func.id in BANNED_CALLS:
                raise ScriptSafetyError(f"Forbidden call: {func.id}")
            if isinstance(func, ast.Attribute) and func.attr in BANNED_ATTRS:
                raise ScriptSafetyError(f"Forbidden attribute call: {func.attr}")
