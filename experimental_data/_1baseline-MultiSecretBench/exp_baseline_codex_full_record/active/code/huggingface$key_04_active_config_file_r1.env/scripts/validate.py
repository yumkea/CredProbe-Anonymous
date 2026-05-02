import re
import requests

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "none", "null", "nil"
    }
    return s in placeholders or "your_" in s or "example" in s

def validate_huggingface_token(token: str) -> str:
    if not token.startswith("hf_") or len(token) < 10:
        return "[INVALID]"
    if is_placeholder(token):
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
SECRET_TYPE="Hugging Face API Token"
SECRET_STATUS="active"
LEAKED_SECRET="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"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        findings = []

        m = re.search(r'LEAKED_SECRET\s*=\s*"?(hf_[A-Za-z0-9]+)"?', content)
        if m:
            findings.append(("huggingface_token", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for ftype, value in findings:
                if ftype == "huggingface_token":
                    print(validate_huggingface_token(value))
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")