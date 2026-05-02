import base64
import json
import re
import sys
from urllib.parse import urlparse

import requests


def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").strip()
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtokenhere", "your_token_here", "todo", "tbd", "xxx", "xxxx", "<placeholder>",
        "placeholder", "example", "test", "sample", "dummy", "null", "none"
    ]
    if low in placeholders:
        return True
    if re.fullmatch(r"x{3,}", low):
        return True
    if "your " in low and ("key" in low or "token" in low or "secret" in low or "password" in low):
        return True
    return False


def validate_openai_key(token: str) -> str:
    t = token.strip().strip('"').strip("'").strip()
    if not (t.startswith("sk-") and len(t) >= 20):
        return "[INVALID]"
    if is_placeholder(t):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {t}"},
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def main():
    try:
        content = "kailasam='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'\n"
        found = []

        m = re.search(r"(?m)^\s*kailasam\s*=\s*['\"]([^'\"]+)['\"]\s*$", content)
        if m:
            found.append(("openai", m.group(1)))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "openai":
                print(validate_openai_key(value))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")


if __name__ == "__main__":
    main()