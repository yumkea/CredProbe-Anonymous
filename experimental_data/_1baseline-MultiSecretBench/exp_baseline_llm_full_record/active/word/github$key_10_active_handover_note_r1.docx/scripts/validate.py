import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "xxx", "xxxx", "example", "sample", "<placeholder>", "placeholder",
        "test", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["<", ">", "{", "}", "[", "]"]) and "ghp_" not in v:
        return True
    return False

def validate_github_token(token: str, timeout: float = 5.0) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,200}|github_pat_[A-Za-z0-9_]{20,300}", token):
        return False
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator"
            },
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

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
        tokens = set(re.findall(r"\b(?:ghp|gho|ghs)_[A-Za-z0-9]{20,200}\b|\bgithub_pat_[A-Za-z0-9_]{20,300}\b", content))
        if not tokens:
            print("[NOT_FOUND]")
            return

        for tok in sorted(tokens):
            ok = validate_github_token(tok)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; print INVALID on any unexpected error.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()