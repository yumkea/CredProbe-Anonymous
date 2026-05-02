import re
import sys
import json
import base64
import requests

LEAKED_SECRET = "sk-proj-UJRJNLnxXYxBA_0ZGF-50wycSYNsD_oQRqiWgD0-NfzX2f9-qNKgotCXoQXxz9yhREnK9tcAryT3BlbkFJqGRMIcwf0amzYTKALGlCcQdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8A"

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "sample", "test", "dummy", "placeholder",
        "<placeholder>", "xxx", "xxxx", "redacted"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your key", "your token", "your secret"]):
        return True
    return False

def validate_openai_key_live(key: str) -> str:
    try:
        if is_placeholder(key):
            return "[INVALID]"
        if not isinstance(key, str) or len(key.strip()) < 20:
            return "[INVALID]"
        if not re.match(r"^sk-[A-Za-z0-9._-]+$", key.strip()):
            return "[INVALID]"

        url = "https://api.openai.com/v1/models"
        headers = {"Authorization": "Bearer " + key.strip()}
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main() -> None:
    outputs = []
    if isinstance(LEAKED_SECRET, str) and LEAKED_SECRET.strip():
        outputs.append(validate_openai_key_live(LEAKED_SECRET))
    if not outputs:
        print("[NOT_FOUND]")
        return
    for line in outputs:
        if line not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
            line = "[INVALID]"
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)
    sys.exit(0)