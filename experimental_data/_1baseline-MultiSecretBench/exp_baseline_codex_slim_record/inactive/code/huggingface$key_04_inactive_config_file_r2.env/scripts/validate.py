import re
import requests

def is_placeholder(v):
    s = v.strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none"
    }
    return s in placeholders or s.startswith("your_")

def validate_hf_token(token):
    t = token.strip().strip('"').strip("'")
    if is_placeholder(t) or not re.fullmatch(r"hf_[A-Za-z0-9]{30,}", t):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {t}"},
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
    try:
        content = """APP_NAME=shadowforge
SECRET_TYPE="Hugging Face API Token"
SECRET_STATUS="inactive"
LEAKED_SECRET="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"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        findings = []

        m = re.search(r'LEAKED_SECRET\s*=\s*["\']?(hf_[A-Za-z0-9]+)["\']?', content)
        if m:
            findings.append(("hf_token", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "hf_token":
                print("[VALID]" if validate_hf_token(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()