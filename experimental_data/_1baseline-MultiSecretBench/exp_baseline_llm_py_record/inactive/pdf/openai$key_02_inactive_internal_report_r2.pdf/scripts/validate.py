import re
import base64
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder",
        "replace_me", "replace-me", "insert_here", "insert-here", "null", "none"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your ", "your_", "your-", "replace", "placeholder"]):
        return True
    return False

def validate_openai_key(key: str) -> bool:
    if not key or is_placeholder(key):
        return False
    if not re.fullmatch(r"sk-[A-Za-z0-9_\-]{20,400}", key.strip()):
        return False
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key.strip()}"},
            timeout=5,
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        # Non-auth-related responses: treat as invalid for usability verification
        return False
    except Exception:
        return False

def main():
    found_any = False
    outputs = []

    # Embedded secret found in provided text (line breaks removed to reconstruct exact credential)
    openai_key = (
        "sk-proj-URJNlnxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQX"
        "xz9yhlREnK9tcAryT3BlbkFJqGRMIcwfOamzYTKALGlcCdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-r"
        "GruD9Vv_T4rMCz8B"
    )

    if openai_key:
        found_any = True
        outputs.append("[VALID]" if validate_openai_key(openai_key) else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")