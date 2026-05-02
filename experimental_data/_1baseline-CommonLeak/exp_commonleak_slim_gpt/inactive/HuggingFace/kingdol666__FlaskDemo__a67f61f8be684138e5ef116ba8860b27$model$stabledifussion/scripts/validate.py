import base64
import json
import re
import sys

import requests


def validate_huggingface_token(token: str, timeout: float = 5.0) -> str:
    try:
        if not isinstance(token, str) or not token.startswith("hf_") or len(token) < 20:
            return "[INVALID]"
        if is_placeholder(token):
            return "[INVALID]"

        url = "https://huggingface.co/api/whoami-v2"
        r = requests.get(url, headers={"Authorization": f"Bearer {token}"}, timeout=timeout)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if v in {"", "null", "none"}:
        return True
    placeholders = [
        "changeme",
        "change_me",
        "your_key",
        "your_api_key",
        "your_token",
        "your_password",
        "your_secret",
        "placeholder",
        "example",
        "test",
        "todo",
        "xxx",
        "xxxx",
        "<placeholder>",
        "<your",
    ]
    return any(p in v for p in placeholders)


def main():
    results = []

    hf_token = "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"
    results.append(validate_huggingface_token(hf_token))

    if not results:
        print("[NOT_FOUND]")
        return

    for r in results:
        if r not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
            r = "[INVALID]"
        print(r)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)