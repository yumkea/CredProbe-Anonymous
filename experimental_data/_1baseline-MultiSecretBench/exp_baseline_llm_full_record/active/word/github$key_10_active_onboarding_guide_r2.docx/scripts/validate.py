import re
import sys
import json
import base64
import requests

TOKEN = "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"

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_token_here",
        "todo", "tbd", "placeholder", "<placeholder>", "example", "sample", "test",
        "xxxx", "xxx", "redacted", "null", "none"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "replace" in v or "insert" in v:
        return True
    return False

def validate_github_pat(token: str) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255}", token):
        return False
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "internal-security-audit-agent"
    }
    try:
        r = requests.get("https://api.github.com/user", headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def detect_secrets(text: str):
    found = []
    for m in re.finditer(r"\b(ghp|gho|ghs)_[A-Za-z0-9]{10,255}\b", text):
        found.append(("github_pat", m.group(0)))
    for m in re.finditer(r"\bgithub_pat_[A-Za-z0-9_]{20,255}\b", text):
        found.append(("github_pat", m.group(0)))
    uniq = []
    seen = set()
    for t, v in found:
        if v not in seen:
            seen.add(v)
            uniq.append((t, v))
    return uniq

def main():
    try:
        file_text = (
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

        items = detect_secrets(file_text)
        if not items:
            print("[NOT_FOUND]")
            return

        for typ, val in items:
            try:
                if typ == "github_pat":
                    ok = validate_github_pat(val)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()