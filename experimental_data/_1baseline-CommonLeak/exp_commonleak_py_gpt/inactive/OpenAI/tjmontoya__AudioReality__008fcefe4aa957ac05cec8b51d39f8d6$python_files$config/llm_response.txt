import base64
import json
import re
import sys
import requests

TIMEOUT = 5

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "xxx", "xxxxxxxx", "<placeholder>", "placeholder", "example", "test",
        "insert_key", "replace_me", "none", "null"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    if set(v) <= {"x", "*", "-"} and len(v) >= 6:
        return True
    return False

def validate_openai_key(key: str) -> bool:
    if not isinstance(key, str) or not key.startswith("sk-") or len(key) < 20:
        return False
    if is_placeholder(key):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=TIMEOUT,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def validate_google_api_key_format(key: str) -> bool:
    if not isinstance(key, str) or not key.startswith("AIza"):
        return False
    if is_placeholder(key):
        return False
    # Common Google API key length is 39 chars total; accept a narrow band to reduce false positives
    if not (35 <= len(key) <= 45):
        return False
    if not re.fullmatch(r"AIza[0-9A-Za-z\-_]{20,60}", key):
        return False
    return True

def validate_generic_api_key_format(key: str) -> bool:
    if not isinstance(key, str):
        return False
    if is_placeholder(key):
        return False
    k = key.strip()
    if len(k) < 16:
        return False
    if not re.fullmatch(r"[0-9a-fA-F]{32,64}", k):
        return False
    return True

def main():
    results = []

    # Embedded values from provided file content
    gpt_api_key = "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"
    clp_int_api_key = "ac37eca7ce769850a8c17bbbc9ab8e8e8658c9ba"
    streetview_api_key = "AIzaSyBIvRdrpXd-Yi86P-dyaDlZwcneBmhzIkY"

    try:
        results.append("[VALID]" if validate_openai_key(gpt_api_key) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    try:
        results.append("[VALID]" if validate_generic_api_key_format(clp_int_api_key) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    try:
        results.append("[VALID]" if validate_google_api_key_format(streetview_api_key) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
        return

    for line in results:
        if line not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
            line = "[INVALID]"
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid overall signal. If nothing printed, print one INVALID.
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)