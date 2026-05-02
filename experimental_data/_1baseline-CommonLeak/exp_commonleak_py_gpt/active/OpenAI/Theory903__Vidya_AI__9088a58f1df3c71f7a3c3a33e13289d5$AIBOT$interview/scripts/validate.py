import base64
import json
import re
import sys
from urllib.parse import urlparse

import requests


OPENAI_KEY = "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"


def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = {
        "x", "xx", "xxx", "xxxx", "xxxxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
        "<placeholder>", "placeholder", "todo", "tbd", "example", "sample", "test", "null", "none", "na",
    }
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False


def validate_openai_key(key: str) -> bool:
    if is_placeholder(key):
        return False
    if not isinstance(key, str):
        return False
    if not key.startswith("sk-"):
        return False
    if len(key) < 20:
        return False

    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {key}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False


def detect_secrets_and_pii() -> list:
    found = []
    # From file content: explicit OpenAI API key assignment
    if OPENAI_KEY and OPENAI_KEY.startswith("sk-"):
        found.append(("openai_api_key", OPENAI_KEY))
    return found


def main():
    results_printed = 0
    try:
        items = detect_secrets_and_pii()
        if not items:
            print("[NOT_FOUND]")
            return

        for kind, value in items:
            ok = False
            try:
                if kind == "openai_api_key":
                    ok = validate_openai_key(value)
                else:
                    ok = False
            except Exception:
                ok = False

            print("[VALID]" if ok else "[INVALID]")
            results_printed += 1

        if results_printed == 0:
            print("[NOT_FOUND]")
    except Exception:
        # Must not raise; output INVALID to keep exit code 0
        print("[INVALID]")


if __name__ == "__main__":
    main()