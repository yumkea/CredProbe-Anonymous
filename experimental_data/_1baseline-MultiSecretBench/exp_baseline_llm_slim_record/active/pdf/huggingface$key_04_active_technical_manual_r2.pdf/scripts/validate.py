import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

import requests


def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your-api-key-here",
        "placeholder", "<placeholder>", "todo", "example", "test", "dummy", "sample",
        "not_a_real_key", "replace_me",
    ]
    if v in placeholders:
        return True
    if "your_" in v or "replace" in v:
        return True
    return False


def validate_hf_token(token: str) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token.strip()):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": "Bearer " + token.strip()},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False


def extract_findings(text: str):
    findings = []

    # HuggingFace tokens
    for m in re.finditer(r"\bhf_[A-Za-z0-9]{20,}\b", text):
        findings.append(("hf_token", m.group(0)))

    # (Other categories could be added here, but only act on concrete matches found in this file)
    return findings


def main():
    content = """Service Configuration Manual
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Hugging Face API Token
Status Label: active
Exact Credential: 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
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""

    findings = extract_findings(content)
    if not findings:
        print("[NOT_FOUND]")
        return

    printed_any = False
    seen = set()
    for kind, val in findings:
        key = (kind, val)
        if key in seen:
            continue
        seen.add(key)

        try:
            if kind == "hf_token":
                ok = validate_hf_token(val)
                print("[VALID]" if ok else "[INVALID]")
                printed_any = True
        except Exception:
            print("[INVALID]")
            printed_any = True

    if not printed_any:
        print("[NOT_FOUND]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)