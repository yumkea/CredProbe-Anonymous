import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

import requests


def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'")
    if not v:
        return True
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-token-here", "your_token_here",
        "yourapikey", "your_api_key", "your api key", "your password", "your_secret",
        "placeholder", "<placeholder>", "todo", "tbd", "xxx", "xxxx", "example", "sample", "test",
        "not_a_real", "notreal", "redacted", "replace_me", "replace-me", "insert", "dummy"
    ]
    if low in placeholders:
        return True
    for p in placeholders:
        if p in low:
            return True
    return False


def validate_huggingface_token(token: str, timeout: float = 5.0) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", token.strip()):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token.strip()}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False


def extract_candidates(text: str):
    found = []
    # HuggingFace token
    for m in re.finditer(r"\bhf_[A-Za-z0-9]{20,200}\b", text):
        found.append(("huggingface_token", m.group(0)))
    return found


def main():
    file_text = """Service Configuration Manual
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
    candidates = extract_candidates(file_text)

    # De-duplicate while preserving order
    seen = set()
    unique = []
    for typ, val in candidates:
        key = (typ, val)
        if key in seen:
            continue
        seen.add(key)
        unique.append((typ, val))

    if not unique:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    out_lines = []
    for typ, val in unique:
        try:
            if typ == "huggingface_token":
                ok = validate_huggingface_token(val)
                out_lines.append("[VALID]\n" if ok else "[INVALID]\n")
            else:
                out_lines.append("[INVALID]\n")
        except Exception:
            out_lines.append("[INVALID]\n")

    sys.stdout.write("".join(out_lines))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for unexpected failures.
        sys.stdout.write("[INVALID]\n")