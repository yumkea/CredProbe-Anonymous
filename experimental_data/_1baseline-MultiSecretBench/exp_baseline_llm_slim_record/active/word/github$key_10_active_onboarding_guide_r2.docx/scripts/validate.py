import re
import sys
import json
import base64
import requests

TOKEN = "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"

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key", "your_api_key", "your_token", "your_password",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "example", "sample", "test", "dummy"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_key_here", "your_token_here", "your_api_key_here", "replace_me"]):
        return True
    return False

def validate_github_pat(token: str, timeout: float = 5.0) -> bool:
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
        r = requests.get("https://api.github.com/user", headers=headers, timeout=timeout)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    try:
        found = []

        # Extract tokens from embedded text (hardcoded credential present)
        text = (
            "Environment Access Onboarding Guide\n"
            "Context\n"
            "This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.\n"
            "Credential Snapshot\n"
            "Secret Type: GitHub Personal Access Token\n"
            "Status Label: active\n"
            "Exact Credential: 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\n"
            "Handling Notes\n"
            "The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.\n"
            "Operational Notes\n"
            "After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.\n"
        )

        for m in re.finditer(r"\b(ghp|gho|ghs)_[A-Za-z0-9]{36,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b", text):
            found.append(m.group(0))

        # Ensure the explicit token is validated even if regex changes
        if TOKEN not in found:
            found.append(TOKEN)

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for tok in found:
            ok = validate_github_pat(tok)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID for the single item if something unexpected happens
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()