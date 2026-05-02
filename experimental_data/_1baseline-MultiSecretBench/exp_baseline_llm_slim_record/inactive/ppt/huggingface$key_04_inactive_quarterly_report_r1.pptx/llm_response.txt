import re
import sys
import base64
import json
import socket
from urllib.parse import urlparse

import requests


FILE_TEXT = """Quarterly Report
Project: ShadowForge
Secret Type: Hugging Face API Token
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: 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
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""


def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key", "your_api_key", "your-token", "your_token",
        "placeholder", "<placeholder>", "example", "sample", "test", "todo", "xxx", "redacted",
        "replace", "insert", "paste", "dummy", "null", "none"
    ]
    return any(p in v for p in placeholders)


def validate_huggingface_token(tok: str) -> bool:
    if not (tok.startswith("hf_") and len(tok) >= 20) or is_placeholder(tok):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {tok}"},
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
    findings = []

    # HuggingFace token
    for m in re.finditer(r'(?<![A-Za-z0-9_])(hf_[A-Za-z0-9]{10,})(?![A-Za-z0-9_])', FILE_TEXT):
        tok = m.group(1)
        findings.append(("huggingface_token", tok))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "huggingface_token":
                ok = validate_huggingface_token(val)
            else:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)