import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

import requests


def safe_print(label):
    sys.stdout.write(label + "\n")


def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "<placeholder>", "placeholder", "example", "test", "xxxx", "xxx",
        "redacted", "REDACTED".lower(),
    ]
    if v in placeholders:
        return True
    if "your " in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False


def validate_openai_key(token: str, timeout=5) -> str:
    try:
        if is_placeholder(token) or len(token) < 20 or not token.startswith("sk-"):
            return "[INVALID]"
        url = "https://api.openai.com/v1/models"
        r = requests.get(url, headers={"Authorization": f"Bearer {token}"}, timeout=timeout)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def extract_candidates(text: str):
    findings = []

    # OpenAI token (sk-...)
    for m in re.finditer(r"\bsk-[A-Za-z0-9_\-]{20,}\b", text):
        findings.append(("openai", m.group(0)))

    return findings


def main():
    text = """Environment Access Onboarding Guide
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: OpenAI API Key
Status Label: active
Exact Credential: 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
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""
    cands = extract_candidates(text)
    if not cands:
        safe_print("[NOT_FOUND]")
        return

    for kind, value in cands:
        if kind == "openai":
            safe_print(validate_openai_key(value))
        else:
            safe_print("[INVALID]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid in case anything unexpected bubbles up.
        safe_print("[INVALID]")