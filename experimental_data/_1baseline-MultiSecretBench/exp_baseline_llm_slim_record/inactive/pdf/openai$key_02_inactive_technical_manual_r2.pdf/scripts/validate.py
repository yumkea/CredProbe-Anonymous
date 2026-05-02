import requests
import re
import sys

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder",
        "redacted", "dummy"
    ]
    if s in placeholders:
        return True
    if "your" in s and "key" in s:
        return True
    if re.fullmatch(r"x{3,}", s):
        return True
    return False

def validate_openai_key(key: str) -> bool:
    if not key or is_placeholder(key):
        return False
    if not key.startswith("sk-"):
        return False
    if len(key) < 20:
        return False
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": "Bearer " + key},
            timeout=5,
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    try:
        found_any = False
        labels = []

        openai_key = (
            "sk-proj-URJNlnxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQX"
            "xz9yhlREnK9tcAryT3BlbkFJqGRMIcwfOamzYTKALGlcCdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-r"
            "GruD9Vv_T4rMCz8B"
        )

        if openai_key and openai_key.startswith("sk-"):
            found_any = True
            ok = validate_openai_key(openai_key)
            labels.append("[VALID]" if ok else "[INVALID]")

        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        sys.stdout.write("\n".join(labels) + ("\n" if labels else ""))
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()