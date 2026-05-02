import re
import base64
import json
import requests

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "sample", "test", "xxx", "xxxx", "<placeholder>",
        "placeholder", "redacted", "dummy", "insert", "replace"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["<", ">", "your ", "insert ", "replace ", "example"]):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid or ""))

def validate_aws_secret_access_key(sak: str) -> bool:
    # AWS secret is 40 chars base64-ish; allow +/=
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak or ""))

def validate_openai_key_live(key: str, timeout: float = 5.0) -> bool:
    if not key or is_placeholder(key):
        return False
    # Minimal format check for modern OpenAI keys (sk- / sk-proj-)
    if not (key.startswith("sk-") and len(key) >= 20):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Other statuses treated as invalid to avoid false VALID
        return False
    except Exception:
        return False

def main():
    # Extracted literals from provided file content
    aws_access_key = "AKIAQJYDURIUH7ASYGEB"
    aws_secret_key = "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"
    openai_api_key = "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"

    findings = []

    # AWS AKID
    if aws_access_key and not is_placeholder(aws_access_key):
        findings.append(("aws_access_key_id", aws_access_key))
    # AWS secret
    if aws_secret_key and not is_placeholder(aws_secret_key):
        findings.append(("aws_secret_access_key", aws_secret_key))
    # OpenAI key
    if openai_api_key and not is_placeholder(openai_api_key):
        findings.append(("openai_api_key", openai_api_key))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "aws_access_key_id":
                ok = validate_aws_access_key_id(value)
                print("[VALID]" if ok else "[INVALID]")
            elif kind == "aws_secret_access_key":
                ok = validate_aws_secret_access_key(value)
                print("[VALID]" if ok else "[INVALID]")
            elif kind == "openai_api_key":
                ok = validate_openai_key_live(value, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; do not print [ERROR]
        print("[INVALID]")