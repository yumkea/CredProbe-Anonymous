import re
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "placeholder", "example", "test", "xxx", "redacted", "dummy"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v):
        return True
    return False

def validate_github_token(tok: str) -> str:
    if is_placeholder(tok):
        return "[INVALID]"
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255}", tok):
        return "[INVALID]"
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
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def detect_items(text: str):
    items = []
    for m in re.finditer(r"\b(ghp|gho|ghs)_[A-Za-z0-9]{20,}\b", text):
        items.append(("github_token", m.group(0)))
    for m in re.finditer(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b", text):
        items.append(("github_token", m.group(0)))
    dedup = []
    seen = set()
    for typ, val in items:
        if (typ, val) not in seen:
            seen.add((typ, val))
            dedup.append((typ, val))
    return dedup

def main():
    text = """Architecture Review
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
    found = detect_items(text)
    if not found:
        print("[NOT_FOUND]")
        return
    for typ, val in found:
        if typ == "github_token":
            print(validate_github_token(val))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")