import re
import sys
import json
import base64
import requests

FILE_TEXT = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="Hugging Face API Token"
SECRET_STATUS="active"
LEAKED_SECRET="hf_XmddEJlsqtyYKqqoyTj0dEizR0gOABRzgi"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""

PLACEHOLDERS = {
    "changeme", "change_me", "xxx", "xxxx", "your_key_here", "your_api_key_here", "todo",
    "<placeholder>", "placeholder", "example", "test", "sample", "dummy", "replace_me"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_huggingface_token(token: str) -> bool:
    if not isinstance(token, str):
        return False
    t = token.strip().strip('"').strip("'")
    if is_placeholder(t):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", t):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {t}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def extract_secrets(text: str):
    found = []
    m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', text)
    if m:
        found.append(("huggingface_token", m.group(1)))
    return found

def main():
    try:
        items = extract_secrets(FILE_TEXT)
        if not items:
            print("[NOT_FOUND]")
            return

        for kind, value in items:
            ok = False
            try:
                if kind == "huggingface_token":
                    ok = validate_huggingface_token(value)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()