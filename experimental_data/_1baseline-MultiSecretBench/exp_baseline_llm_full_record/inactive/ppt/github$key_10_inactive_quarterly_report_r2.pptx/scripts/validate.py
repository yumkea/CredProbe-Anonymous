import re
import sys
import base64
import json
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "xxx", "example", "<placeholder>", "placeholder", "test", "dummy",
        "sample", "replace_me", "replace-me", "redacted"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "replace", "placeholder", "example", "dummy", "redact"]):
        return True
    return False

def validate_github_token(tok: str) -> bool:
    if is_placeholder(tok):
        return False
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,200}", tok) and not re.fullmatch(r"github_pat_[A-Za-z0-9_]{20,250}", tok):
        return False
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {tok}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator"
            },
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    found_any = False
    outputs = []

    text = """Quarterly Report
Project: ShadowForge
Secret Type: GitHub Personal Access Token
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""

    tokens = set(re.findall(r"\b(?:ghp|gho|ghs)_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b", text))
    for tok in tokens:
        found_any = True
        outputs.append("[VALID]" if validate_github_token(tok) else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)
    sys.exit(0)