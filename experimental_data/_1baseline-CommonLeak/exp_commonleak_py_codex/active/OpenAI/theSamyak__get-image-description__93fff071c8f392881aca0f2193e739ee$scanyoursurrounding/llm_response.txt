import re
import base64
import json
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    bad = {"xxx", "test", "example", "todo", "changeme", "your_key_here", "placeholder", "<placeholder>"}
    if s in bad:
        return True
    for k in ["your_", "_here", "example", "dummy", "sample"]:
        if k in s:
            return True
    return False

def validate_aws_access_key(k: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", k) is not None

def validate_aws_secret_key(k: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", k) is not None

def validate_openai_key_live(k: str) -> bool:
    if not k.startswith("sk-") or len(k) < 20:
        return False
    if is_placeholder(k):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {k}"},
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
    openai_key = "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"

    findings.append(validate_aws_access_key(aws_access_key))
    findings.append(validate_aws_secret_key(aws_secret_key))
    findings.append(validate_openai_key_live(openai_key))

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