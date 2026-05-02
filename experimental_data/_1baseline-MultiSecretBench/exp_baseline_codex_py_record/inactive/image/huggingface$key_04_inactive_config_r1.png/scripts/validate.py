import re
import requests

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().strip('"').strip("'").lower()
    placeholders = {
        "", "xxx", "xxxx", "xxxxx", "changeme", "change_me", "your_key_here",
        "your_api_key_here", "todo", "<placeholder>", "placeholder", "example", "test", "null", "none"
    }
    return s in placeholders

def validate_hf_token(token: str) -> str:
    t = token.strip().strip('"').strip("'")
    if is_placeholder(t):
        return "[INVALID]"
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", t):
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {t}"},
            timeout=5
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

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

        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if m:
            findings.append(("huggingface_token", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "huggingface_token":
                print(validate_hf_token(value))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()