import requests
import re
import sys

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    if v in ("", "null", "none"):
        return True
    placeholders = [
        "changeme", "change_me", "your_key", "your_api_key", "your_token",
        "replace_me", "todo", "tbd", "example", "sample", "test", "<placeholder>", "xxx"
    ]
    return any(p in v for p in placeholders)

def validate_openai_key(key: str) -> bool:
    if not key.startswith("sk-") or len(key) < 20 or is_placeholder(key):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5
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

    key = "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"

    if re.fullmatch(r"sk-[A-Za-z0-9_\-]{16,}", key or ""):
        found.append(("openai", key))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "openai":
                ok = validate_openai_key(value)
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
        sys.exit(0)