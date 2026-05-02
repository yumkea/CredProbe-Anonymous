import re
import base64
import json
import requests

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "sample", "test", "<placeholder>", "placeholder",
        "xxxx", "xxx", "redacted", "replace_me"
    ]
    if v in placeholders:
        return True
    if "your" in v and "key" in v:
        return True
    return False

def validate_openai_key(token: str) -> bool:
    if is_placeholder(token):
        return False
    if not token.startswith("sk-"):
        return False
    if len(token) < 20:
        return False
    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {token}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def extract_candidates(text: str):
    # Join likely-wrapped OpenAI key segments from the file
    compact = re.sub(r"[ \t\r\n]+", "", text)
    # Accept typical OpenAI key charset: letters, digits, underscore, hyphen
    m = re.search(r"sk-[A-Za-z0-9_\-]{20,}", compact)
    return [m.group(0)] if m else []

def main():
    file_text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this OpenAI API Key matches the runbook exactly: sk-proj-
URJNlnxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgo
tCXoQXxz9yhlREnK9tcAryT3BlbkFJqGRMlcwfOamzYTKALGlcCd
yCtv_ytlbQ1FrPfpkPtzm_Qv0pm5kfhWX4-rGruD9Vv_T4rMCz8A
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
    try:
        candidates = extract_candidates(file_text)
        if not candidates:
            print("[NOT_FOUND]")
            return

        for tok in candidates:
            try:
                ok = validate_openai_key(tok)
                print("[VALID]" if ok else "[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()