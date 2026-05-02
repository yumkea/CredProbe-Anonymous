import re
import json
import base64
import requests

OPENAI_KEY = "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"

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
    "yourtokenhere", "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder",
    "sample", "dummy", "insert_here"
}

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().strip('"').strip("'").lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if "your_" in v or "your-" in v:
        return True
    if "replace" in v and ("me" in v or "this" in v):
        return True
    return False

def validate_openai_key_live(key: str) -> bool:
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
        # Non-auth errors: treat as invalid for deterministic output
        return False
    except Exception:
        return False

def main():
    found = []

    # Detect OpenAI token(s)
    if isinstance(OPENAI_KEY, str) and re.search(r"\bsk-[A-Za-z0-9_\-]{10,}\b", OPENAI_KEY):
        found.append(("openai", OPENAI_KEY))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "openai":
                ok = validate_openai_key_live(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; produce deterministic output
        print("[INVALID]")