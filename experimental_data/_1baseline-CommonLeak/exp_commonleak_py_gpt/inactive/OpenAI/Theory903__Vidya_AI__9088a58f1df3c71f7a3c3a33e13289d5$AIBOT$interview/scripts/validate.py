import re
import base64
import json
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "example", "test", "dummy", "placeholder", "<placeholder>", "xxxx", "xxx"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"[x\*]{6,}", v):
        return True
    return False

def validate_openai_key_live(token: str) -> bool:
    try:
        if not token or is_placeholder(token):
            return False
        # Basic sanity check: OpenAI keys are typically "sk-" prefixed
        if not token.startswith("sk-"):
            return False
        headers = {"Authorization": f"Bearer {token}"}
        r = requests.get("https://api.openai.com/v1/models", headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # For other statuses, treat as invalid (avoid flakiness assumptions)
        return False
    except Exception:
        return False

def main():
    # Extracted from provided file content (embedded as literal)
    openai_api_key = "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"

    found_any = False
    outputs = []

    # Detect OpenAI token
    if openai_api_key and openai_api_key.startswith("sk-"):
        found_any = True
        outputs.append("[VALID]" if validate_openai_key_live(openai_api_key) else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; on unexpected error, mark as invalid (and keep exit code 0)
        print("[INVALID]")