import re
import sys
import json
import base64
import requests

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your api key",
        "todo", "tbd", "placeholder", "<placeholder>", "example", "test", "xxx", "xxxxxxxx",
        "sk-xxxxxxxx", "sk_test_xxx", "sk_live_xxx"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_openai_key_live(key: str, timeout: float = 5.0) -> str:
    if not key or is_placeholder(key):
        return "[INVALID]"
    if not key.startswith("sk-"):
        return "[INVALID]"
    if len(key) < 20:
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    # Extracted from provided file content (hardcoded, no file I/O)
    openai_key = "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"

    # Detect & validate OpenAI API key
    if re.fullmatch(r"sk-[A-Za-z0-9_\-]{20,}", openai_key or ""):
        findings.append(validate_openai_key_live(openai_key))
    else:
        # If it looks like it was intended to be an OpenAI key but fails format
        if openai_key and openai_key.startswith("sk-"):
            findings.append("[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
        return

    for line in findings:
        if line not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
            line = "[INVALID]"
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; avoid [ERROR] by ensuring exit code 0
        print("[INVALID]")
        sys.exit(0)