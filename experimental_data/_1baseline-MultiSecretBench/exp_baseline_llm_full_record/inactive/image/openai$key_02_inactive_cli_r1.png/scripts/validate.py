import re
import sys
import base64
import requests

OPENAI_KEY = "sk-proj-URJNlnxXyXbA_OZGF-50wycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQXxz9yhREnK9tcAryT3BlbkFJqGRMIcwf0amzYTKALGlCdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B"

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "placeholder", "<placeholder>", "todo", "example", "test", "dummy", "xxx", "xxxx"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x+", v):
        return True
    return False

def validate_openai_key_live(key: str) -> bool:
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

def main():
    try:
        found_any = False
        results = []

        if OPENAI_KEY and OPENAI_KEY.startswith("sk-"):
            found_any = True
            ok = validate_openai_key_live(OPENAI_KEY)
            results.append("[VALID]" if ok else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
            return

        for line in results:
            print(line)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()