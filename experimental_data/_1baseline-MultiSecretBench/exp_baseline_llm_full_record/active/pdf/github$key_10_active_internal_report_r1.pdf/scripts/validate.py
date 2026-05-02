import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

import requests

TIMEOUT = 5

FILE_TEXT = r"""Internal Incident Review
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: GitHub Personal Access Token
Status Label: active
Exact Credential: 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
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your_api_key",
    "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder", "redacted",
    "na", "n/a", "none", "null", "undefined"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def http_validate_github_token(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}", token):
        return "[INVALID]"
    try:
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "internal-audit-validator"
        }
        r = requests.get("https://api.github.com/user", headers=headers, timeout=TIMEOUT)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        # Unknown response: treat as invalid to avoid false VALID
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def find_github_tokens(text: str):
    tokens = set()
    for m in re.finditer(r"\b(ghp|gho|ghs)_[A-Za-z0-9]{20,}\b", text):
        tokens.add(m.group(0))
    for m in re.finditer(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b", text):
        tokens.add(m.group(0))
    return sorted(tokens)

def main():
    try:
        found = []

        # Primary targeted detection for this file: GitHub PAT
        gh_tokens = find_github_tokens(FILE_TEXT)
        for tok in gh_tokens:
            found.append(("github_pat", tok))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in found:
            if kind == "github_pat":
                sys.stdout.write(http_validate_github_token(value) + "\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()