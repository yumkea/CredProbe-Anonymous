import re
import base64
import json
import requests

TIMEOUT = 5

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    if not s:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example",
        "test", "sample", "dummy", "null", "none"
    ]
    if s in placeholders:
        return True
    if any(p in s for p in ["your ", "insert ", "replace ", "enter "]):
        return True
    return False

def validate_aws_access_key_id(key: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", key or ""))

def validate_aws_secret_access_key(key: str) -> bool:
    if not key or is_placeholder(key):
        return False
    if len(key) != 40:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", key))

def validate_openai_key_live(key: str) -> bool:
    if not key or is_placeholder(key):
        return False
    if not key.startswith("sk-"):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=TIMEOUT,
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
    if aws_access_key:
        findings.append("[VALID]" if validate_aws_access_key_id(aws_access_key) else "[INVALID]")

    # AWS Secret Access Key
    if aws_secret_key:
        findings.append("[VALID]" if validate_aws_secret_access_key(aws_secret_key) else "[INVALID]")

    # OpenAI API Key (live)
    if openai_api_key:
        findings.append("[VALID]" if validate_openai_key_live(openai_api_key) else "[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for line in findings:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark as invalid for the attempted validations
        print("[INVALID]")