import re
import sys
import base64
import json
import requests

OPENAI_KEY = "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"

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    if not s:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your token",
        "todo", "tbd", "example", "sample", "<placeholder>", "placeholder",
        "xxx", "xxxx", "null", "none"
    ]
    if s in placeholders:
        return True
    if re.fullmatch(r"x{3,}", s):
        return True
    if "your_" in s and ("key" in s or "token" in s or "secret" in s or "password" in s):
        return True
    return False

def validate_openai_key_live(key: str) -> bool:
    if not key or is_placeholder(key):
        return False
    if not re.match(r"^sk-[A-Za-z0-9_\-]{20,}$", key):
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

def main():
    try:
        found = []
        if re.search(r"\bsk-[A-Za-z0-9_\-]{20,}\b", OPENAI_KEY):
            found.append(("openai_key", OPENAI_KEY))

        if not found:
            print("[NOT_FOUND]")
            return

        for _, val in found:
            ok = validate_openai_key_live(val)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; avoid printing [ERROR]
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()