import re
import base64
import requests

OPENAI_KEY = "sk-proj-URJNlnxXyXbA_OZGF-50wycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQXxz9yhREnK9tcAryT3BlbkFJqGRMIcwf0amzYTKALGlCdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B"

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "placeholder", "example", "test", "dummy", "xxxx", "xxx", "redacted"
    ]
    return any(p in v for p in placeholders)

def validate_openai_key(key: str) -> bool:
    if is_placeholder(key):
        return False
    if not isinstance(key, str) or not key.startswith("sk-") or len(key) < 20:
        return False
    if not re.fullmatch(r"sk-[A-Za-z0-9_\-\.]+", key):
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

def main():
    outputs = []

    try:
        if OPENAI_KEY and OPENAI_KEY.startswith("sk-"):
            outputs.append("[VALID]" if validate_openai_key(OPENAI_KEY) else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")