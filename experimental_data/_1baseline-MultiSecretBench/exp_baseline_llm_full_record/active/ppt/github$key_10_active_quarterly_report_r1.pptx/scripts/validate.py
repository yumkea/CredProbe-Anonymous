import re
import sys
import base64
import json
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "sample", "placeholder", "<placeholder>", "xxx",
        "xxxx", "000000", "null", "none", "password", "secret", "token"
    ]
    if v in placeholders:
        return True
    if "your" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_github_token(token: str) -> str:
    if is_placeholder(token) or len(token) < 20:
        return "[INVALID]"
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255}", token):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator"
            },
            timeout=5
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        content = """Quarterly Report
Project: ShadowForge
Secret Type: GitHub Personal Access Token
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: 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
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        found = []

        # GitHub token
        for m in re.finditer(r"\b(ghp|gho|ghs)_[A-Za-z0-9]{20,255}\b|\bgithub_pat_[A-Za-z0-9_]{20,255}\b", content):
            found.append(("github_pat", m.group(0)))

        # De-duplicate
        seen = set()
        uniq = []
        for t, v in found:
            if v not in seen:
                uniq.append((t, v))
                seen.add(v)

        if not uniq:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for t, v in uniq:
            if t == "github_pat":
                sys.stdout.write(validate_github_token(v) + "\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; output INVALID per constraints
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()