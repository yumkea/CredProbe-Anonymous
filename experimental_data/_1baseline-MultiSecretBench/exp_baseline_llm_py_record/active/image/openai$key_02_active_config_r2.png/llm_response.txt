import base64
import json
import re
import sys
import urllib.parse

import requests


def is_placeholder(s: str) -> bool:
    s2 = s.strip().lower()
    placeholders = [
        "changeme",
        "change_me",
        "your_key_here",
        "your-api-key",
        "your_api_key",
        "your token",
        "your_token",
        "todo",
        "tbd",
        "example",
        "sample",
        "test",
        "xxx",
        "<placeholder>",
        "placeholder",
        "redacted",
        "dummy",
        "null",
        "none",
    ]
    if not s2:
        return True
    if s2 in placeholders:
        return True
    for p in placeholders:
        if p in s2:
            return True
    return False


def validate_openai_key(key: str, timeout: float = 5.0) -> bool:
    if not key or is_placeholder(key):
        return False
    if not key.startswith("sk-"):
        return False
    if len(key) < 20:
        return False
    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {key}"}
    r = requests.get(url, headers=headers, timeout=timeout)
    if r.status_code == 200:
        return True
    if r.status_code in (401, 403):
        return False
    return False


def main():
    found_any = False
    outputs = []

    # Embedded extracted value(s) from provided file content
    leaked_secret = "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"

    # Validate OpenAI API Key live
    if leaked_secret:
        found_any = True
        try:
            ok = validate_openai_key(leaked_secret, timeout=5.0)
            outputs.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        sys.stdout.write(line + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; also must not print [ERROR]
        print("[INVALID]")