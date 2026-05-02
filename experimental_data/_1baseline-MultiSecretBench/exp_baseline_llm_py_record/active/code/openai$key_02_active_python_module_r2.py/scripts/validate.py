import re
import sys
import requests

LEAKED_SECRET = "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"

def is_placeholder(s: str) -> bool:
    s_low = s.strip().lower()
    if not s_low:
        return True
    placeholders = [
        "changeme", "change_me", "your_key", "yourapikey", "your_api_key", "your-token", "your_token",
        "todo", "tbd", "example", "sample", "test", "dummy", "<placeholder>", "placeholder", "xxx", "xxxx",
        "redacted", "insert", "replace"
    ]
    return any(p in s_low for p in placeholders)

def validate_openai_key(key: str) -> bool:
    if not isinstance(key, str):
        return False
    if is_placeholder(key):
        return False
    if not re.match(r"^sk-[A-Za-z0-9_\-]{20,}$", key):
        return False
    url = "https://api.openai.com/v1/models"
    try:
        r = requests.get(url, headers={"Authorization": f"Bearer {key}"}, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main() -> None:
    try:
        found = []
        if isinstance(LEAKED_SECRET, str) and LEAKED_SECRET.strip():
            found.append(("openai_api_key", LEAKED_SECRET))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for _, val in found:
            ok = validate_openai_key(val)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()