import re
import sys
import base64
import requests

FILE_TEXT = "kailasam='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'\n"

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "<placeholder>", "placeholder", "todo", "tbd", "xxx", "example", "test", "dummy",
        "sample", "replace_me", "replace-this", "insert", "null", "none"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v:
            return True
    return False

def extract_openai_keys(text: str):
    keys = set()
    for m in re.finditer(r"(sk-(?:proj-)?[A-Za-z0-9_\-]{20,})", text):
        keys.add(m.group(1))
    return list(keys)

def validate_openai_key(key: str) -> str:
    try:
        if is_placeholder(key) or len(key) < 20:
            return "[INVALID]"
        url = "https://api.openai.com/v1/models"
        headers = {"Authorization": f"Bearer {key}"}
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
        outputs = []
        openai_keys = extract_openai_keys(FILE_TEXT)
        for k in openai_keys:
            outputs.append(validate_openai_key(k))

        if not outputs:
            print("[NOT_FOUND]")
            return

        for o in outputs:
            print(o)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()