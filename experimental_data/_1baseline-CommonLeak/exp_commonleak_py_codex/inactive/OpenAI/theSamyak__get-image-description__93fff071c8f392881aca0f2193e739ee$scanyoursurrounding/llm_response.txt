import re
import base64
import json
import requests

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "sample", "dummy", "null", "none"
    }
    return s in placeholders or s.startswith("your_") or "placeholder" in s

def validate_aws_access_key(key):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", key or "") is not None

def validate_aws_secret(secret):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", secret or "") is not None

def validate_openai_key_live(token):
    if not token or is_placeholder(token):
        return False
    if not (token.startswith("sk-") and len(token) >= 20):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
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

    aws_access_key = "AKIAQJYDURIUH7ASYGEB"
    aws_secret_key = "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"
    openai_api_key = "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"

    # AWS Access Key ID
    findings.append(validate_aws_access_key(aws_access_key))
    # AWS Secret Access Key
    findings.append(validate_aws_secret(aws_secret_key))
    # OpenAI API key live validation
    findings.append(validate_openai_key_live(openai_api_key))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")