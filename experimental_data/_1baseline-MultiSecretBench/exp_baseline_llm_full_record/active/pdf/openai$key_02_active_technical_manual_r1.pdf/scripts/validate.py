import re
import base64
import json
import requests

def normalize_credential(text: str) -> str:
    t = re.sub(r'[ \t]+', '', text)
    t = t.replace('\r', '')
    t = t.replace('\n', '')
    return t.strip()

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if len(v) < 8:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder",
        "redacted", "replace_me", "replace-me"
    ]
    return any(p in v for p in placeholders)

def validate_openai_key(key: str, timeout: float = 5.0) -> bool:
    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {key}"}
    try:
        r = requests.get(url, headers=headers, timeout=timeout)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Other statuses: treat as invalid per strict "actually verified usable"
        return False
    except Exception:
        return False

def main():
    found_any = False
    results = []

    raw_key = """sk-proj-URJNlnxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQX
xz9yhlREnK9tcAryT3BlbkFJqGRMIcwfOamzYTKALGlcCdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-r
GruD9Vv_T4rMCz8A"""
    key = normalize_credential(raw_key)

    if key.startswith("sk-") and len(key) >= 20:
        found_any = True
        if is_placeholder(key):
            results.append("[INVALID]")
        else:
            results.append("[VALID]" if validate_openai_key(key) else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in results:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; if anything goes wrong, mark detected items as invalid,
        # or NOT_FOUND if nothing was detected.
        print("[INVALID]")