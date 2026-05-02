import re
import sys
import base64
import json
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    if v in {"", "null", "none"}:
        return True
    placeholders = [
        "changeme", "change_me", "your_", "replace", "placeholder", "example", "sample",
        "todo", "fixme", "xxx", "<", ">", "test", "dummy"
    ]
    return any(p in v for p in placeholders)

def validate_github_token(tok: str) -> bool:
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255}", tok or ""):
        return False
    if is_placeholder(tok):
        return False
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {tok}",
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

def main():
    found_any = False
    outputs = []

    content = r"""Environment Access Onboarding Guide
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

    # Extract GitHub tokens
    tokens = set(re.findall(r"\b(ghp_[A-Za-z0-9]{36,255}|gho_[A-Za-z0-9]{36,255}|ghs_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255})\b", content))
    for tok in tokens:
        found_any = True
        try:
            outputs.append("[VALID]" if validate_github_token(tok) else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; emit INVALID for safety.
        print("[INVALID]")
        sys.exit(0)