import re
import sys
import base64
import json
from urllib.parse import urlparse

import requests

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your api key", "todo",
        "<placeholder>", "placeholder", "example", "test", "xxx", "redacted", "dummy",
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_openai_key(key: str, timeout: float = 5.0) -> bool:
    if not isinstance(key, str):
        return False
    k = key.strip()
    if not k.startswith("sk-") or len(k) < 20:
        return False
    if is_placeholder(k):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {k}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    try:
        found_any = False
        results = []

        openai_key = (
            "sk-proj-URJNlnxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQX"
            "xz9yhlREnK9tcAryT3BlbkFJqGRMIcwfOamzYTKALGlcCdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-r"
            "GruD9Vv_T4rMCz8B"
        )

        if openai_key and openai_key.startswith("sk-"):
            found_any = True
            results.append("[VALID]" if validate_openai_key(openai_key) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
            return

        for line in results:
            if line in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                print(line)
            else:
                print("[INVALID]")
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)