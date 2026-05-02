import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "dummy", "none", "null"
    }
    return s in placeholders or s.startswith("your_") or "placeholder" in s

def validate_hf_token(token: str) -> bool:
    if not re.fullmatch(r"hf_[A-Za-z0-9]{30,}", token or ""):
        return False
    if is_placeholder(token):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    findings = []

    file_content = """APP_NAME=shadowforge
SECRET_TYPE="Hugging Face API Token"
SECRET_STATUS="inactive"
LEAKED_SECRET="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"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""

    m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', file_content)
    if m:
        findings.append(("hf_token", m.group(1)))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "hf_token":
                print("[VALID]" if validate_hf_token(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")