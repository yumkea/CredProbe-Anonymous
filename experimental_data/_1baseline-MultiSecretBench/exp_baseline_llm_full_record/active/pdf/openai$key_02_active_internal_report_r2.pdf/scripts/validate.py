import re
import sys
import json
import base64
import requests

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "sample", "test", "xxxx", "xxx", "<placeholder>",
        "placeholder", "redacted", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= 40:
            return True
    return False

def validate_openai_key_live(key: str, timeout: float = 5.0) -> bool:
    # Live validation per spec: /v1/models 200 => VALID, 401/403 => INVALID
    try:
        if not key or is_placeholder(key):
            return False
        # Basic format sanity: OpenAI keys are typically sk-...
        if not key.startswith("sk-") or len(key) < 20:
            return False
        headers = {"Authorization": f"Bearer {key}"}
        r = requests.get("https://api.openai.com/v1/models", headers=headers, timeout=timeout)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Other statuses treated as invalid for usability
        return False
    except Exception:
        return False

def main():
    found_any = False
    outputs = []

    # Embedded credential extracted from provided file content.
    openai_key = (
        "sk-proj-URJNlnxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQX"
        "xz9yhlREnK9tcAryT3BlbkFJqGRMIcwfOamzYTKALGlcCdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-r"
        "GruD9Vv_T4rMCz8A"
    )

    # Detect OpenAI token pattern presence (avoid false positives; key is explicit)
    if isinstance(openai_key, str) and openai_key.startswith("sk-") and len(openai_key) >= 20:
        found_any = True
        ok = validate_openai_key_live(openai_key)
        outputs.append("[VALID]" if ok else "[INVALID]")

    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for line in outputs:
        sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID on any unexpected failure and exit 0.
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)