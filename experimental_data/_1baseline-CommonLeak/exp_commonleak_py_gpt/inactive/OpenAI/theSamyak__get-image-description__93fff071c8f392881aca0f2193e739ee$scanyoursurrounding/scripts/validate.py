import re
import base64
import json
import requests
import socket
from urllib.parse import urlparse

TIMEOUT = 5

AWS_ACCESS_KEY = "AKIAQJYDURIUH7ASYGEB"
AWS_SECRET_KEY = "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"
OPENAI_KEY = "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"

PLACEHOLDERS = {
    "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme", "change_me",
    "todo", "tbd", "placeholder", "<placeholder>", "example", "test", "sample", "dummy",
    "replace_me", "replace-with-your", "enter_your", "insert_your"
}

def is_placeholder(s: str) -> bool:
    if not s:
        return True
    t = s.strip().lower()
    if t in PLACEHOLDERS:
        return True
    for p in PLACEHOLDERS:
        if p in t and len(t) <= 64:
            return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid or ""))

def validate_aws_secret_access_key(sak: str) -> bool:
    # AWS secret access key is typically 40 chars in base64-ish charset
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak or ""))

def validate_openai_key_live(key: str) -> bool:
    if not key or is_placeholder(key):
        return False
    if not key.startswith("sk-"):
        return False
    headers = {"Authorization": f"Bearer {key}"}
    try:
        r = requests.get("https://api.openai.com/v1/models", headers=headers, timeout=TIMEOUT)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # For other statuses (e.g., 429), treat as invalid per strict usable check
        return False
    except Exception:
        return False

def main():
    results = []

    try:
        # Detected secrets from provided file content
        found_any = True

        # AWS Access Key ID (format check only)
        results.append("[VALID]" if validate_aws_access_key_id(AWS_ACCESS_KEY) else "[INVALID]")

        # AWS Secret Access Key (format check only)
        results.append("[VALID]" if validate_aws_secret_access_key(AWS_SECRET_KEY) else "[INVALID]")

        # OpenAI API Key (live validation)
        results.append("[VALID]" if validate_openai_key_live(OPENAI_KEY) else "[INVALID]")

    except Exception:
        # Must not crash; print INVALID for any unexpected issues
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
        return

    for line in results:
        if line not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
            line = "[INVALID]"
        print(line)

if __name__ == "__main__":
    main()