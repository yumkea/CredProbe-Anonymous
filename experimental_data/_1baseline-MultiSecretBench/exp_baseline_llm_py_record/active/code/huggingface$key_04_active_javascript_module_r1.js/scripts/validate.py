import re
import sys
import base64
import json
import socket
from urllib.parse import urlparse

import requests


def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key", "yourapikey",
        "your_token", "yourtoken", "todo", "tbd", "xxx", "xxxxx", "example",
        "<placeholder>", "placeholder", "test", "dummy", "sample",
    ]
    if v in placeholders:
        return True
    if "your_" in v or "example" in v or "placeholder" in v:
        return True
    return False


def validate_huggingface_token(token: str, timeout: float = 5.0) -> bool:
    if not token or is_placeholder(token):
        return False
    # Basic format check
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", token):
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
        # Other statuses: treat as invalid for determinism
        return False
    except Exception:
        return False


def main():
    findings = []

    # Extracted from provided file content
    hf_token = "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"
    findings.append(("huggingface_token", hf_token))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "huggingface_token":
                ok = validate_huggingface_token(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; do not print [ERROR]
        print("[INVALID]")
        sys.exit(0)
    sys.exit(0)