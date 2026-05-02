import re
import requests

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "placeholder", "example", "test", "dummy", "none", "null"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_huggingface_token(token: str) -> bool:
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token or ""):
        return False
    if is_placeholder(token):
        return False
    try:
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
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
        content = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="Hugging Face API Token"
SECRET_STATUS="inactive"
LEAKED_SECRET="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"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
        findings = []

        m = re.search(r'LEAKED_SECRET\s*=\s*"?(hf_[A-Za-z0-9]+)"?', content)
        if m:
            findings.append(("huggingface_token", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "huggingface_token":
                print("[VALID]" if validate_huggingface_token(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()