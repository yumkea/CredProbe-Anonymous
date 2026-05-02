import base64
import json
import re
import sys
import time
from urllib.parse import urlparse

import requests


def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your_api_key",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test", "dummy",
        "replace_me", "replace-me", "redacted"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your " in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False


def validate_openai_key(key: str, timeout: float = 5.0) -> str:
    k = key.strip().strip('"').strip("'")
    if is_placeholder(k) or len(k) < 20 or not k.startswith("sk-"):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {k}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def main():
    outputs = []

    # Embedded extracted value(s) from provided file content
    leaked_secret = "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"

    if leaked_secret:
        outputs.append(validate_openai_key(leaked_secret, timeout=5.0))

    if not outputs:
        print("[NOT_FOUND]")
        return

    for o in outputs:
        sys.stdout.write(o + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output invalid on unexpected error, exit 0
        print("[INVALID]")