import re
import sys
import requests

OPENAI_KEY = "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"

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "<placeholder>", "placeholder", "example", "test", "todo", "xxxx", "xxx",
        "redacted", "dummy", "sample"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v:
            return True
    return False

def validate_openai_key(key: str) -> bool:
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
            headers={"Authorization": "Bearer " + key},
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
    try:
        found = []

        if isinstance(OPENAI_KEY, str) and OPENAI_KEY:
            if re.fullmatch(r"sk-[A-Za-z0-9_\-]{10,400}", OPENAI_KEY):
                found.append(("openai", OPENAI_KEY))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in found:
            ok = False
            if kind == "openai":
                ok = validate_openai_key(value)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()