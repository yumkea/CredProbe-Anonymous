import re
import base64
import json
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "sample", "test", "xxx", "xxxxx", "<placeholder>",
        "replace_me", "replace-this", "dummy"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your" in v and "key" in v:
        return True
    return False

def validate_openai_key(key: str) -> bool:
    try:
        if not key.startswith("sk-") or len(key) < 20 or is_placeholder(key):
            return False
        url = "https://api.openai.com/v1/models"
        headers = {"Authorization": f"Bearer {key}"}
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    outputs = []

    # Extracted from provided file content (joined line breaks exactly as key content implies)
    openai_key = (
        "sk-proj-"
        "URJNlnxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo"
        "tCXoQXxz9yhlREnK9tcAryT3BlbkFJqGRMlcwfOamzYTKALGlcCd"
        "yCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8A"
    )

    found_any = True
    try:
        outputs.append("[VALID]" if validate_openai_key(openai_key) else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    if not found_any or not outputs:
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
        try:
            print("[INVALID]")
        except Exception:
            pass