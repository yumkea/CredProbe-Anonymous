import re
import sys
import base64
import json
import socket
from urllib.parse import urlparse

try:
    import requests
except Exception:
    requests = None

FILE_TEXT = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the GitHub Personal Access Token here so we can verify the integration:
ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
    "todo", "tbd", "example", "sample", "test", "dummy", "placeholder", "<placeholder>",
    "xxxx", "xxx", "redacted"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('\'"').strip()
    if not v:
        return True
    low = v.lower()
    if low in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", low):
        return True
    if "your_" in low and ("key" in low or "token" in low or "secret" in low or "password" in low):
        return True
    return False

def http_get(url, headers=None, timeout=5):
    if requests is None:
        return None
    try:
        return requests.get(url, headers=headers or {}, timeout=timeout)
    except Exception:
        return None

def validate_github_token(tok: str) -> bool:
    if is_placeholder(tok):
        return False
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255}", tok):
        return False
    r = http_get("https://api.github.com/user", headers={"Authorization": f"Bearer {tok}", "User-Agent": "internal-audit-validator"}, timeout=5)
    if r is None:
        return False
    if r.status_code == 200:
        return True
    if r.status_code in (401, 403):
        return False
    return False

def find_github_tokens(text: str):
    # Keep conservative: only common prefixes
    pattern = re.compile(r"\b(?:ghp|gho|ghs)_[A-Za-z0-9]{20,255}\b|\bgithub_pat_[A-Za-z0-9_]{20,255}\b")
    return list(dict.fromkeys(pattern.findall(text)))

def main():
    results = []
    tokens = find_github_tokens(FILE_TEXT)

    for t in tokens:
        try:
            ok = validate_github_token(t)
            results.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for line in results:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid detection outcome
        print("[INVALID]")
        sys.exit(0)