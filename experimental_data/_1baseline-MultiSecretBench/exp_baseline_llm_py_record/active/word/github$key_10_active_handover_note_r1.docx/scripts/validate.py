import re
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your token here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "dummy", "sample", "redacted"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in placeholders):
        if len(v) <= 32:
            return True
    return False

def validate_github_pat(token: str) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,200}|github_pat_[A-Za-z0-9_]{20,400}", token):
        return False
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator/1.0",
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

def extract_secrets(text: str):
    found = []
    for m in re.finditer(r"\b(ghp|gho|ghs)_[A-Za-z0-9]{20,200}\b|\bgithub_pat_[A-Za-z0-9_]{20,400}\b", text):
        found.append(("github_pat", m.group(0)))
    return found

def main():
    try:
        content = """Project Handover Note
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: GitHub Personal Access Token
Status Label: active
Exact Credential: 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
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""
        secrets = extract_secrets(content)
        if not secrets:
            print("[NOT_FOUND]")
            return

        for kind, value in secrets:
            ok = False
            if kind == "github_pat":
                ok = validate_github_pat(value)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()