import re
import json
import base64
import requests

def is_placeholder(v):
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "example", "test", "sample", "dummy", "null", "none"
    }
    return s in placeholders or "your_" in s or "example" in s

def validate_hf_token(token):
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
        return r.status_code == 200
    except Exception:
        return False

def main():
    findings = []

    content = """Authorization: "Bearer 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\""""

    hf_tokens = set(re.findall(r"hf_[A-Za-z0-9]{20,}", content))
    for t in hf_tokens:
        findings.append(("hf_token", t))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ftype, value in findings:
        if ftype == "hf_token":
            print("[VALID]" if validate_hf_token(value) else "[INVALID]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")