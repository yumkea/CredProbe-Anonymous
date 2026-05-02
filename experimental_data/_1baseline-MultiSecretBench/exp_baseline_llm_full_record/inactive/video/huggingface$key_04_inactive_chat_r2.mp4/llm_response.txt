import re
import sys
import json
import base64
import requests

TOKEN = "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"

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "yourtokenhere", "your_token_here", "todo", "tbd", "xxx", "xxxxx", "<placeholder>",
        "example", "sample", "test", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["<your", "replace_me", "replace-with", "redacted"]):
        return True
    return False

def validate_hf_token(token: str, timeout: float = 5.0) -> bool:
    if not isinstance(token, str):
        return False
    token = token.strip()
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", token):
        return False

    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {token}"}
    try:
        r = requests.get(url, headers=headers, timeout=timeout)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    findings = []

    if re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", TOKEN.strip()):
        findings.append(("huggingface_token", TOKEN))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "huggingface_token":
                ok = validate_hf_token(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; and must not output [ERROR]
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)