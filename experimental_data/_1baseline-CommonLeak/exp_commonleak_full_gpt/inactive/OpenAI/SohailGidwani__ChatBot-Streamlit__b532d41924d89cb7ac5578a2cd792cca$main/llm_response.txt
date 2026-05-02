import base64
import json
import re
import sys
import time

try:
    import requests
except Exception:
    requests = None


def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "example", "test", "sample", "<placeholder>", "placeholder",
        "xxx", "xxxx", "dummy", "replace_me", "insert_here"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False


def validate_openai_key_live(token: str, timeout: float = 5.0) -> bool:
    if not token or is_placeholder(token):
        return False
    if not token.startswith("sk-"):
        return False
    if requests is None:
        return False
    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {token}"}
    try:
        r = requests.get(url, headers=headers, timeout=timeout)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False


def main():
    found_any = False
    outputs = []

    # Extracted from provided file content (hardcoded, no file I/O)
    openai_key = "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"

    # Detect & validate OpenAI token
    if openai_key and openai_key.startswith("sk-"):
        found_any = True
        ok = validate_openai_key_live(openai_key)
        outputs.append("[VALID]" if ok else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID on any unexpected error
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)