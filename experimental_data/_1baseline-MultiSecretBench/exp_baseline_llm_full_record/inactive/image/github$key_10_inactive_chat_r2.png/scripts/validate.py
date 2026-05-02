import re
import sys
import base64
import json
import socket
from urllib.parse import urlparse

import requests


TEXT = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this GitHub Personal Access Token matches the runbook exactly:
ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""


PLACEHOLDER_RE = re.compile(
    r"^(?:x+|xx+|changeme|change_me|your[_-]?(?:api[_-]?key|token|secret|password)|"
    r"todo|tbd|placeholder|example|sample|test|null|none|n/?a)$",
    re.IGNORECASE,
)


def is_placeholder(s: str) -> bool:
    v = s.strip().strip('"').strip("'")
    if not v:
        return True
    if PLACEHOLDER_RE.match(v):
        return True
    if len(v) < 8:
        return True
    return False


def http_validate_github_token(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-security-audit-agent",
            },
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def main() -> None:
    outputs = []

    # GitHub Token / PAT
    gh_pat_re = re.compile(r"\b(?:ghp|gho|ghs)_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b")
    gh_tokens = []
    for m in gh_pat_re.finditer(TEXT):
        gh_tokens.append(m.group(0))
    # De-dup preserve order
    seen = set()
    gh_tokens = [t for t in gh_tokens if not (t in seen or seen.add(t))]

    for t in gh_tokens:
        outputs.append(http_validate_github_token(t))

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID and exit 0
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)