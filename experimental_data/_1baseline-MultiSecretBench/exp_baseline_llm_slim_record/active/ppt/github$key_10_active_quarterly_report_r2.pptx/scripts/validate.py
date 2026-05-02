import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

import requests


TOKEN = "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"


PLACEHOLDER_RE = re.compile(
    r"^(?:x{3,}|your[_-]?(?:api[_-]?)?key[_-]?here|changeme|change[_-]?me|todo|tbd|null|none|example|test|sample|placeholder|<placeholder>)$",
    re.IGNORECASE,
)


def is_placeholder(s: str) -> bool:
    s2 = s.strip()
    return (not s2) or bool(PLACEHOLDER_RE.match(s2))


def github_token_format_ok(tok: str) -> bool:
    # GitHub classic PAT: ghp_ + 36 chars (commonly); accept 30-200 for safety
    if not isinstance(tok, str):
        return False
    if is_placeholder(tok):
        return False
    if not re.fullmatch(r"(?:ghp|gho|ghs)_[A-Za-z0-9]{20,200}|github_pat_[A-Za-z0-9_]{20,250}", tok.strip()):
        return False
    return True


def validate_github_pat(tok: str) -> bool:
    # Live validation: call GitHub API
    try:
        headers = {
            "Authorization": f"Bearer {tok}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "internal-audit-validator",
        }
        r = requests.get("https://api.github.com/user", headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Other status codes treated as invalid (conservative)
        return False
    except Exception:
        return False


def main():
    results = []

    tok = TOKEN
    if github_token_format_ok(tok):
        results.append("[VALID]" if validate_github_pat(tok) else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for line in results:
            print(line)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output invalid if something unexpected occurs.
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)
    sys.exit(0)