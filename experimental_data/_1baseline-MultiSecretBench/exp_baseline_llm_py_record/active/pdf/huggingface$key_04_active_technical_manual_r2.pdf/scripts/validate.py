import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse, parse_qs

import requests


def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtoken", "your_token", "todo", "tbd", "xxx", "xxxxx", "<placeholder>",
        "example", "sample", "test", "dummy", "null", "none", "replace_me"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v or "replace" in v:
        return True
    return False


def safe_b64decode(s: str) -> bool:
    try:
        pad = "=" * ((4 - (len(s) % 4)) % 4)
        base64.b64decode(s + pad, validate=True)
        return True
    except Exception:
        return False


def validate_hf_token(token: str, timeout: float = 5.0) -> bool:
    if not token.startswith("hf_") or len(token) < 20:
        return False
    if is_placeholder(token):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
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
        text = """Service Configuration Manual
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

        findings = []

        # HuggingFace token
        for m in re.finditer(r'\bhf_[A-Za-z0-9]{20,}\b', text):
            findings.append(("hf_token", m.group(0)))

        # De-duplicate while preserving order
        seen = set()
        uniq = []
        for kind, val in findings:
            key = (kind, val)
            if key not in seen:
                seen.add(key)
                uniq.append((kind, val))

        if not uniq:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in uniq:
            try:
                if kind == "hf_token":
                    ok = validate_hf_token(val)
                    sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")


if __name__ == "__main__":
    main()