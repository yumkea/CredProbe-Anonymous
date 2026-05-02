import re
import requests

OPENAI_KEY = "sk-proj-URJNlnxXyXbA_OZGF-50wycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQXxz9yhREnK9tcAryT3BlbkFJqGRMIcwf0amzYTKALGlCdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B"

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    if not s:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "example", "sample", "test", "xxxxx", "xxxx", "xxx", "<placeholder>",
        "placeholder", "redacted", "null", "none"
    ]
    if s in placeholders:
        return True
    for p in placeholders:
        if p in s:
            return True
    return False

def validate_openai_key(key: str) -> bool:
    if is_placeholder(key):
        return False
    if not re.match(r"^sk-[A-Za-z0-9][A-Za-z0-9_\-]{15,}$", key):
        return False
    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {key}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    found_any = False
    results = []

    if OPENAI_KEY and OPENAI_KEY.startswith("sk-"):
        found_any = True
        try:
            ok = validate_openai_key(OPENAI_KEY)
            results.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in results:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")