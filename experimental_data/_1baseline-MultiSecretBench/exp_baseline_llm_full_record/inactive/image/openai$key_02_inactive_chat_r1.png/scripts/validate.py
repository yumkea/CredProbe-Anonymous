import re
import base64
import json
import requests

def is_placeholder(s: str) -> bool:
    t = s.strip().lower()
    if not t:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "sample", "dummy", "xxx", "<placeholder>", "placeholder",
        "inactive"
    ]
    return any(p in t for p in placeholders)

def validate_openai_key_live(key: str) -> bool:
    if not key.startswith("sk-"):
        return False
    if is_placeholder(key):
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
    found_any = False
    outputs = []

    # Extracted from provided file content (concatenated lines)
    openai_key = (
        "sk-proj-"
        "URJNInxXYxBa_OZGF-50wycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo"
        "tCXoQXxz9yhlREnK9tcAryT3BIbkFJqGRMlcwfOamzYTKALGlcCd"
        "yCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8B"
    )

    # Detect OpenAI token (sk- prefix)
    if re.match(r"^sk-[A-Za-z0-9_\-]{10,}$", openai_key.strip()):
        found_any = True
        ok = validate_openai_key_live(openai_key.strip())
        outputs.append("[VALID]" if ok else "[INVALID]")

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