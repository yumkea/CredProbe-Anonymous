import re
import base64
import json
import requests

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme", "todo",
        "<placeholder>", "example", "test", "sample", "dummy", "replace_me"
    }
    if s in placeholders:
        return True
    if "your_" in s and ("key" in s or "token" in s or "secret" in s):
        return True
    return False

def validate_aws_access_key(key):
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", key or ""))

def validate_aws_secret_key(secret):
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", secret or ""))

def validate_openai_key_live(token):
    if not token or is_placeholder(token):
        return False
    if not token.startswith("sk-"):
        return False
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        return resp.status_code == 200
    except Exception:
        return False

def main():
    findings = []

    aws_access_key = "AKIAQJYDURIUH7ASYGEB"
    aws_secret_key = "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"
    openai_api_key = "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"

    findings.append(validate_aws_access_key(aws_access_key))
    findings.append(validate_aws_secret_key(aws_secret_key))
    findings.append(validate_openai_key_live(openai_api_key))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")