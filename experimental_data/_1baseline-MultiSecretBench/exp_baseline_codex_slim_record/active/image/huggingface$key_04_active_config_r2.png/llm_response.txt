import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "none", "null", "undefined"
    }
    return s in placeholders or "your_" in s or s.startswith("example")

def validate_huggingface_token(token: str) -> str:
    if not token or is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        content = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="Hugging Face API Token"
SECRET_STATUS="active"
LEAKED_SECRET="hf_XmddEJlsqtyYKqqoyTj0dEizR0gOABRzgi"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
        findings = []

        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if m:
            findings.append(validate_huggingface_token(m.group(1)))

        if findings:
            for f in findings:
                print(f)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")