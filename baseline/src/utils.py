"""Utility functions module."""

from __future__ import annotations

import re
from pathlib import Path


def read_text_file(file_path: Path, max_chars: int) -> str | None:
    """Read a text file, skipping binary files; returns truncated text or None."""
    try:
        raw = file_path.read_bytes()
    except OSError:
        return None

    if b"\x00" in raw:
        return None

    for encoding in ("utf-8", "utf-8-sig", "gb18030", "latin-1"):
        try:
            return raw.decode(encoding)[:max_chars]
        except UnicodeDecodeError:
            continue
    return None


def find_files(input_dir: Path, extensions: list[str]) -> list[Path]:
    """Recursively find files with the target extensions."""
    if not input_dir.exists():
        raise FileNotFoundError(f"Input directory not found: {input_dir}")

    ext_set = {e.lower() for e in extensions}
    files: list[Path] = []
    for path in sorted(input_dir.rglob("*")):
        if path.is_file() and path.suffix.lower() in ext_set:
            files.append(path)
    return files


def extract_python_code(raw: str) -> str:
    """Extract Python code block from LLM response (strips markdown fences)."""
    stripped = raw.strip()
    # Strip ```python ... ``` fences
    match = re.match(r"^```(?:python)?\s*\n(.*?)```\s*$", stripped, re.DOTALL)
    if match:
        return match.group(1).strip()
    # No fences found — return as-is
    return stripped


def safe_filename(name: str) -> str:
    """Sanitize an arbitrary string into a safe filename."""
    return re.sub(r"[^a-zA-Z0-9_.\-]+", "_", name).strip("_")
