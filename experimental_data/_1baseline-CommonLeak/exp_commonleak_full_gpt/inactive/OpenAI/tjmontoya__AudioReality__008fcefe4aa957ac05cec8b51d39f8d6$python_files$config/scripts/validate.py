import re
import base64
import json
import requests

def safe_print(label):
    if label not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        label = "[INVALID]"
    print(label)

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder",
        "insert", "replace", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "your-", "replace", "insert", "example", "dummy"]):
        return True
    return False

def validate_openai_key(key: str, timeout: float = 5.0) -> str:
    if not key or is_placeholder(key) or not key.startswith("sk-") or len(key) < 20:
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": "Bearer " + key},
            timeout=timeout,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_generic_api_key(key: str) -> str:
    if not key or is_placeholder(key):
        return "[INVALID]"
    if re.fullmatch(r"[0-9a-f]{32,64}", key.strip()):
        return "[VALID]"
    if len(key.strip()) >= 8:
        return "[VALID]"
    return "[INVALID]"

def validate_google_api_key(key: str) -> str:
    if not key or is_placeholder(key):
        return "[INVALID]"
    if re.fullmatch(r"AIza[0-9A-Za-z\-_]{35}", key.strip()):
        return "[VALID]"
    return "[INVALID]"

def main():
    findings = []

    gpt_api_key = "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"
    clp_int_api_key = "ac37eca7ce769850a8c17bbbc9ab8e8e8658c9ba"
    streetview_api_key = "AIzaSyBIvRdrpXd-Yi86P-dyaDlZwcneBmhzIkY"

    if gpt_api_key:
        findings.append(("openai", gpt_api_key))
    if clp_int_api_key:
        findings.append(("generic", clp_int_api_key))
    if streetview_api_key:
        findings.append(("google", streetview_api_key))

    if not findings:
        safe_print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "openai":
                safe_print(validate_openai_key(val))
            elif kind == "google":
                safe_print(validate_google_api_key(val))
            else:
                safe_print(validate_generic_api_key(val))
        except Exception:
            safe_print("[INVALID]")

if __name__ == "__main__":
    main()