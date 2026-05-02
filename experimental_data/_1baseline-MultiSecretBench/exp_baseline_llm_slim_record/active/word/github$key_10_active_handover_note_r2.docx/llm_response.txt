import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_token_here",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder"
    ]
    if v in placeholders:
        return True
    if all(c in "x*_-" for c in v) and len(v) >= 6:
        return True
    return False

def validate_github_pat(token: str) -> bool:
    if is_placeholder(token):
        return False
    # Basic format check
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,200}|github_pat_[A-Za-z0-9_]{20,300}", token):
        return False
    try:
        resp = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator"
            },
            timeout=5,
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    found = []

    text = r"""Project Handover Note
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

    # GitHub token detection (high confidence)
    for m in re.finditer(r"\b(ghp|gho|ghs)_[A-Za-z0-9]{20,200}\b|\bgithub_pat_[A-Za-z0-9_]{20,300}\b", text):
        found.append(("github_pat", m.group(0)))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        ok = False
        if kind == "github_pat":
            ok = validate_github_pat(value)
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid for any detected items, or NOT_FOUND if none were detected.
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)