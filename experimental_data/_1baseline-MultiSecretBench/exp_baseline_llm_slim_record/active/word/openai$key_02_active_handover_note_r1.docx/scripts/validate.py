import re
import base64
import json
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "sample", "<placeholder>", "placeholder", "xxx",
        "redacted", "replace_me", "replace-me", "test", "dummy"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "your-", "insert_", "insert-", "replace_", "replace-"]) and len(v) <= 64:
        return True
    return False

def validate_openai_key_live(token: str) -> bool:
    if is_placeholder(token):
        return False
    if not token.startswith("sk-") or len(token) < 20:
        return False
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    found_any = False
    outputs = []

    # Embedded detected credential from file content
    openai_key = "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"

    # Validate OpenAI API key live
    found_any = True
    outputs.append("[VALID]" if validate_openai_key_live(openai_key) else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")