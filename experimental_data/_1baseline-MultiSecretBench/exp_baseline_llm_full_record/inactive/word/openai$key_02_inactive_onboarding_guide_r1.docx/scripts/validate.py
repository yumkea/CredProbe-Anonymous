import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "placeholder", "example", "test", "xxxx", "xxx", "redacted"
    ]
    return any(p in v for p in placeholders)

def validate_openai_key(key: str) -> bool:
    if not key or is_placeholder(key):
        return False
    if not re.fullmatch(r"sk-[A-Za-z0-9_\-]{20,}", key):
        return False
    url = "https://api.openai.com/v1/models"
    try:
        r = requests.get(url, headers={"Authorization": f"Bearer {key}"}, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Other status codes: treat as invalid (cannot confirm validity)
        return False
    except Exception:
        return False

def main():
    found_any = False

    # Extracted from provided file content (hardcoded, no file I/O)
    openai_key = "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"

    validations = []

    if openai_key:
        found_any = True
        validations.append(validate_openai_key(openai_key))

    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for ok in validations:
        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat unexpected errors as invalid for one discovered item.
        sys.stdout.write("[INVALID]\n")
        sys.exit(0)