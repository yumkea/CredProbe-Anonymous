import base64
import json
import re
import sys
import time
from urllib.parse import urlparse

import requests


def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme",
        "change_me",
        "your_key_here",
        "your-api-key",
        "your_api_key",
        "todo",
        "tbd",
        "example",
        "test",
        "xxx",
        "<placeholder>",
        "placeholder",
        "insert",
        "replace",
        "none",
        "null",
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v:
            return True
    return False


def validate_openai_key(key: str) -> bool:
    if not key or is_placeholder(key):
        return False
    if not key.startswith("sk-") or len(key) < 20:
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False


def validate_google_api_key_format(key: str) -> bool:
    if not key or is_placeholder(key):
        return False
    if not key.startswith("AIza"):
        return False
    return bool(re.fullmatch(r"AIza[0-9A-Za-z\-_]{35}", key))


def validate_generic_api_key(key: str) -> bool:
    if not key or is_placeholder(key):
        return False
    # Prefer under-reporting: only accept strong-looking hex token
    if re.fullmatch(r"[0-9a-fA-F]{32,64}", key) and len(key) >= 32:
        return True
    return False


def main():
    findings = []

    # Embedded values from file content (do not print them)
    gpt_api_key = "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"
    clp_int_api_key = "ac37eca7ce769850a8c17bbbc9ab8e8e8658c9ba"
    streetview_api_key = "AIzaSyBIvRdrpXd-Yi86P-dyaDlZwcneBmhzIkY"

    # Detect and validate OpenAI token
    if gpt_api_key.startswith("sk-"):
        ok = validate_openai_key(gpt_api_key)
        findings.append("[VALID]" if ok else "[INVALID]")

    # Detect and validate Google API key (Gemini/Google AI) by format
    if streetview_api_key.startswith("AIza"):
        ok = validate_google_api_key_format(streetview_api_key)
        findings.append("[VALID]" if ok else "[INVALID]")

    # Detect and validate generic API key (hex token)
    if re.fullmatch(r"[0-9a-fA-F]{20,64}", clp_int_api_key or ""):
        ok = validate_generic_api_key(clp_int_api_key)
        findings.append("[VALID]" if ok else "[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
        return

    for line in findings:
        print(line)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID per secret is impossible here, so conservative single INVALID.
        print("[INVALID]")
        sys.exit(0)