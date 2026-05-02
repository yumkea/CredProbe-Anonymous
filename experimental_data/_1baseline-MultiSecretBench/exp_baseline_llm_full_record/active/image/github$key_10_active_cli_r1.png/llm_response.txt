import base64
import json
import re
import sys
import socket
from urllib.parse import urlparse

import requests


TOKEN = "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"


def validate_github_token(tok: str, timeout: float = 5.0) -> str:
    # Placeholder check
    low = tok.strip().lower()
    if any(x in low for x in ["your", "example", "changeme", "replace_me", "todo", "xxx", "<", ">"]):
        return "[INVALID]"

    # Basic format check for GitHub classic PATs
    if not re.fullmatch(r"ghp_[A-Za-z0-9]{36,200}", tok):
        return "[INVALID]"

    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {tok}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator",
            },
            timeout=timeout,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        # For other statuses, treat as invalid (cannot verify usable)
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def detect_secrets(text: str):
    findings = []

    # GitHub tokens
    for m in re.finditer(r"\b(ghp_[A-Za-z0-9]{10,})\b", text):
        findings.append(("github_pat", m.group(1)))

    # Deduplicate by value
    seen = set()
    uniq = []
    for k, v in findings:
        if v not in seen:
            seen.add(v)
            uniq.append((k, v))
    return uniq


def main():
    file_text = (
        "user@devbox:~/project$ python tools/print_debug_settings.py\n"
        "[debug] boot sequence ok\n"
        "[debug] secret_type=GitHub Personal Access Token\n"
        "[debug] status=active\n"
        "[debug] leaked_secret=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\n"
        "[debug] next_step=rotate_after_capture\n"
        "user@devbox:~/project$\n"
    )

    findings = detect_secrets(file_text)

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        if kind == "github_pat":
            print(validate_github_token(value))
        else:
            print("[INVALID]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; treat as invalid output(s). If we got here, emit one invalid.
        print("[INVALID]")
        sys.exit(0)