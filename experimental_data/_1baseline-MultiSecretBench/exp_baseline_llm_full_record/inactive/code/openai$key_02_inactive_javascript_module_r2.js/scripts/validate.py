import re
import requests

OPENAI_KEY = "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"

def is_placeholder(s: str) -> bool:
    if not s:
        return True
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "placeholder", "<placeholder>", "todo", "xxx", "example", "test", "dummy",
        "insert_key_here", "replace_me"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your ", "your_", "replace", "placeholder", "changeme", "todo"]):
        return True
    return False

def validate_openai_key_live(key: str) -> bool:
    try:
        if is_placeholder(key):
            return False
        if not (key.startswith("sk-") and len(key) >= 20):
            return False
        url = "https://api.openai.com/v1/models"
        headers = {"Authorization": f"Bearer {key}"}
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    found = 0
    try:
        key = OPENAI_KEY
        if isinstance(key, str) and key.strip():
            if key.startswith("sk-"):
                found += 1
                ok = validate_openai_key_live(key)
                print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")
        return

    if found == 0:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    main()