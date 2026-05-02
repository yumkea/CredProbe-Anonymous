import re
import sys
import base64
import json
import requests

OPENAI_KEY = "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"

def looks_like_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "placeholder", "<placeholder>", "example", "test", "xxx", "redacted",
        "replace_me", "insert_key_here"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"[x\*]{6,}", v):
        return True
    return False

def validate_openai_key(key: str) -> str:
    try:
        if looks_like_placeholder(key):
            return "[INVALID]"
        if not isinstance(key, str):
            return "[INVALID]"
        k = key.strip()
        if not k.startswith("sk-"):
            return "[INVALID]"
        if len(k) < 20:
            return "[INVALID]"
        url = "https://api.openai.com/v1/models"
        headers = {"Authorization": "Bearer " + k}
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        found = []
        # Only one target present in provided content: OpenAI API key
        if isinstance(OPENAI_KEY, str) and OPENAI_KEY.strip():
            found.append(("openai_api_key", OPENAI_KEY))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for _, value in found:
            sys.stdout.write(validate_openai_key(value) + "\n")
    except Exception:
        # Must not crash; emit INVALID for any unexpected failure
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()