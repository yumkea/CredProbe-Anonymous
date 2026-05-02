import re
import requests

FILE_TEXT = r'''APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="Hugging Face API Token"
SECRET_STATUS="active"
LEAKED_SECRET="hf_XmddEJlsqtyYKqqoyTj0dEizR0gOABRzgi"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
'''

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
    "todo", "tbd", "example", "test", "dummy", "placeholder", "<placeholder>", "xxx", "xxxx"
}

def is_placeholder(v: str) -> bool:
    s = v.strip().strip('"').strip("'").lower()
    if not s:
        return True
    if s in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", s):
        return True
    if "your_" in s and ("key" in s or "token" in s or "secret" in s or "password" in s):
        return True
    return False

def validate_hf_token(tok: str) -> bool:
    if is_placeholder(tok):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", tok.strip()):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {tok.strip()}"},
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
    # Explicit leaked secret
    for m in re.finditer(r'LEAKED_SECRET\s*=\s*"?(hf_[A-Za-z0-9]+)"?', text):
        found.append(("huggingface_token", m.group(1)))
    # Generic hf_ tokens if present
    for m in re.finditer(r'\bhf_[A-Za-z0-9]{20,}\b', text):
        val = m.group(0)
        if ("huggingface_token", val) not in found:
            found.append(("huggingface_token", val))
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
                    ok = validate_hf_token(value)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; if something unexpected happens, conservatively mark invalid once.
        print("[INVALID]")

if __name__ == "__main__":
    main()