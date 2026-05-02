import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "placeholder", "example", "test", "dummy",
        "sample", "null", "none"
    }
    return s in placeholders

def validate_hf_token(token: str) -> str:
    t = token.strip()
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", t):
        return "[INVALID]"
    if is_placeholder(t):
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
    findings = []

    content = """APP_NAME=shadowforge
SECRET_TYPE="Hugging Face API Token"
SECRET_STATUS="inactive"
LEAKED_SECRET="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"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""

    m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
    if m:
        findings.append(("huggingface_token", m.group(1)))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        if kind == "huggingface_token":
            print(validate_hf_token(value))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")