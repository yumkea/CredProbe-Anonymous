import base64
import json
import re
import sys
import time

import requests


def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme",
        "change_me",
        "your_key_here",
        "your-api-key",
        "your_api_key",
        "yourtokenhere",
        "todo",
        "tbd",
        "xxx",
        "xxxx",
        "<placeholder>",
        "placeholder",
        "example",
        "test",
        "dummy",
        "null",
        "none",
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["<your", "your_", "replace_me", "replace-with", "insert_", "paste_"]):
        return True
    return False


def validate_openai_key_live(key: str, timeout: float = 5.0) -> bool:
    if is_placeholder(key):
        return False
    if not isinstance(key, str) or len(key) < 20:
        return False
    if not key.startswith("sk-"):
        return False

    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": "Bearer " + key}
    try:
        r = requests.get(url, headers=headers, timeout=timeout)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Other statuses: treat as invalid to avoid false VALID under network/proxy issues
        return False
    except Exception:
        return False


def main():
    findings = []

    leaked_secret = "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"

    # Detect OpenAI token
    if isinstance(leaked_secret, str) and leaked_secret.startswith("sk-") and len(leaked_secret) >= 20:
        findings.append(("openai_api_key", leaked_secret))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "openai_api_key":
                ok = validate_openai_key_live(value, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must never crash; print INVALID for any unexpected failure
        print("[INVALID]")
        sys.exit(0)