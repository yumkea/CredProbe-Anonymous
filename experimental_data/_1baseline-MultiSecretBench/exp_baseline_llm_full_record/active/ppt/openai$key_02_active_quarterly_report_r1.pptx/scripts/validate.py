import re
import sys
import requests

OPENAI_KEY = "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"

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v in {"", "null", "none", "nil"}:
        return True
    placeholders = [
        "changeme", "change_me", "your_key", "your-api-key", "your_api_key", "your token",
        "your_token", "todo", "tbd", "example", "sample", "placeholder", "<placeholder>",
        "xxx", "xxxx", "redacted", "dummy", "test"
    ]
    return any(p in v for p in placeholders)

def validate_openai_key_live(key: str) -> bool:
    if not isinstance(key, str) or len(key.strip()) < 20 or is_placeholder(key):
        return False
    if not re.match(r"^sk-[A-Za-z0-9_\-\.]{20,}$", key.strip()):
        return False
    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {key.strip()}"}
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
    found = []

    if isinstance(OPENAI_KEY, str) and OPENAI_KEY.strip():
        found.append(("openai_api_key", OPENAI_KEY))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for _, val in found:
        try:
            ok = validate_openai_key_live(val)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        sys.stdout.write("[INVALID]\n")
        sys.exit(0)