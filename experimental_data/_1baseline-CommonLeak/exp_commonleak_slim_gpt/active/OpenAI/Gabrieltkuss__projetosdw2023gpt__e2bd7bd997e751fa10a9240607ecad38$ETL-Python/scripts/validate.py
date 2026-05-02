import re
import json
import base64
import requests

OPENAI_KEY = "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"

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key", "yourapikey",
    "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test", "sample",
    "replace_me", "replace-me", "insert_here", "insert-here", "null", "none"
}

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    t = s.strip().strip('"').strip("'")
    if not t:
        return True
    low = t.lower()
    if low in PLACEHOLDERS:
        return True
    if any(p in low for p in ["your ", "your_", "replace", "placeholder", "changeme", "todo"]):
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
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    found = []

    # Detect OpenAI token (sk- prefix) from embedded content
    if isinstance(OPENAI_KEY, str) and OPENAI_KEY.startswith("sk-"):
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
        print("[INVALID]")