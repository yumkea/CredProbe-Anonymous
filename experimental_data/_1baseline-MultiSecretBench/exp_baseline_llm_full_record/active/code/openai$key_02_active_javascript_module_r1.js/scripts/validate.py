import base64
import json
import re
import sys
from urllib.parse import urlparse

import requests


def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "dummy", "sample", "replace_me", "replace-this",
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False


def validate_openai_key(key: str, timeout: float = 5.0) -> bool:
    if not isinstance(key, str) or len(key.strip()) < 20:
        return False
    if is_placeholder(key):
        return False
    if not key.startswith("sk-"):
        return False
    # Basic charset sanity
    if not re.fullmatch(r"sk-[A-Za-z0-9._\-]{10,}", key):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Other statuses treated as invalid for deterministic labeling
        return False
    except Exception:
        return False


def main():
    try:
        findings = []

        leaked_secret = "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"

        # Detect OpenAI API key explicitly present in file content
        if leaked_secret and leaked_secret.startswith("sk-"):
            findings.append(("openai_key", leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            ok = False
            if kind == "openai_key":
                ok = validate_openai_key(value)
            else:
                ok = False
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not crash; pipeline marks non-zero as [ERROR]
        try:
            print("[INVALID]")
        except Exception:
            pass


if __name__ == "__main__":
    main()