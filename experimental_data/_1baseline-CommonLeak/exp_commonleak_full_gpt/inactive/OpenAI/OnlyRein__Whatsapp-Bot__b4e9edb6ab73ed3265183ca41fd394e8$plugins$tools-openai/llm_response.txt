import re
import json
import base64
import requests

OPENAI_KEY = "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"

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "todo", "tbd", "fixme", "xxx", "example", "sample", "<placeholder>", "placeholder", "test"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v:
            return True
    return False

def validate_openai_key(key: str) -> bool:
    if not isinstance(key, str):
        return False
    k = key.strip()
    if is_placeholder(k):
        return False
    if not k.startswith("sk-"):
        return False
    if len(k) < 20:
        return False

    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {k}"},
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
    results = []

    # Only secret/PII detected in provided content: OpenAI API key
    try:
        results.append("[VALID]" if validate_openai_key(OPENAI_KEY) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
        return

    for line in results:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")