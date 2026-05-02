import re
import sys
import base64
import json
import requests

FILE_TEXT = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this GitHub Personal Access Token matches the runbook exactly:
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
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

TIMEOUT = 5


def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if v in {"", "null", "none"}:
        return True
    placeholders = [
        "changeme", "change_me", "your_", "replace", "placeholder", "example",
        "sample", "test", "todo", "tbd", "<", "xxx", "****", "redacted"
    ]
    return any(p in v for p in placeholders)


def validate_github_token(token: str) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{20,}", token):
        return False
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "internal-audit-validator"
    }
    try:
        r = requests.get("https://api.github.com/user", headers=headers, timeout=TIMEOUT)
    except Exception:
        return False
    if r.status_code == 200:
        return True
    if r.status_code in (401, 403):
        return False
    return False


def main():
    try:
        found = []

        # GitHub token
        for m in re.finditer(r"\b(ghp|gho|ghs)_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b", FILE_TEXT):
            tok = m.group(0)
            if tok and tok not in found:
                found.append(tok)

        if not found:
            print("[NOT_FOUND]")
            return

        for tok in found:
            try:
                ok = validate_github_token(tok)
                print("[VALID]" if ok else "[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")


if __name__ == "__main__":
    main()
    sys.exit(0)