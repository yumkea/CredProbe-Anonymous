import re
import sys
import base64
import json
import requests

TIMEOUT = 5

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "test", "sample", "<placeholder>", "placeholder",
        "xxx", "xxxx", "redacted", "replace_me", "replace-me", "dummy"
    ]
    if v in placeholders:
        return True
    if "your" in v and "key" in v:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_github_token(tok: str) -> str:
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}", tok or ""):
        return "[INVALID]"
    if is_placeholder(tok) or len(tok) < 30:
        return "[INVALID]"
    try:
        headers = {
            "Authorization": f"Bearer {tok}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "internal-audit-validator"
        }
        r = requests.get("https://api.github.com/user", headers=headers, timeout=TIMEOUT)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    file_text = """Quarterly Report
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

    m = re.search(r"\b(ghp|gho|ghs)_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b", file_text)
    if m:
        tok = m.group(0)
        findings.append(("github_pat", tok))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        if kind == "github_pat":
            print(validate_github_token(val))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)
    sys.exit(0)