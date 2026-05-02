import re
import json
import base64
import requests

TIMEOUT = 5

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your_api_key",
        "your token", "your_token", "todo", "tbd", "xxx", "example", "test", "<placeholder>",
        "placeholder", "replace", "put_your", "insert", "dummy", "sample"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "replace" in v:
        return True
    return False

def validate_hf_token(token: str) -> bool:
    if not token or is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token.strip()):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token.strip()}"},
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

    # Extracted from file:
    hf_token = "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"
    findings.append(("huggingface_token", hf_token))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "huggingface_token":
                ok = validate_hf_token(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()