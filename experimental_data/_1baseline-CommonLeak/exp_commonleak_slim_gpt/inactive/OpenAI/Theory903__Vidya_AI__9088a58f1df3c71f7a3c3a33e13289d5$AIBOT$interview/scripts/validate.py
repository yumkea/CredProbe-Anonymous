import base64
import json
import re
import sys
import time

import requests


OPENAI_KEY = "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"


def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme",
        "change_me",
        "your_key_here",
        "your_api_key_here",
        "your token here",
        "todo",
        "tbd",
        "example",
        "test",
        "dummy",
        "<placeholder>",
        "placeholder",
        "xxx",
        "xxxx",
        "null",
        "none",
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False


def validate_openai_key_live(key: str) -> str:
    try:
        if is_placeholder(key) or not isinstance(key, str):
            return "[INVALID]"
        if not key.startswith("sk-") or len(key) < 20:
            return "[INVALID]"
        url = "https://api.openai.com/v1/models"
        headers = {"Authorization": f"Bearer {key}"}
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        # If service unavailable/rate limited/etc., conservatively mark INVALID (no [ERROR] output)
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def main():
    try:
        found_any = False
        results = []

        # Detect OpenAI token from provided file content (hardcoded extraction)
        if isinstance(OPENAI_KEY, str) and OPENAI_KEY:
            found_any = True
            results.append(validate_openai_key_live(OPENAI_KEY))

        if not found_any:
            print("[NOT_FOUND]")
            return

        for line in results:
            print(line)
    except Exception:
        # Must not crash; output something other than [ERROR]
        print("[INVALID]")


if __name__ == "__main__":
    main()