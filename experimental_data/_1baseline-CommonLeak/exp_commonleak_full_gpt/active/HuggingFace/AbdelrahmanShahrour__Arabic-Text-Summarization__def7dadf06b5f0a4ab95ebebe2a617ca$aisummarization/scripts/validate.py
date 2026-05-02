import re
import base64
import json
import requests

TOKEN = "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"

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_token_here",
        "todo", "tbd", "xxx", "xxxxxxxx", "<placeholder>", "placeholder", "example", "test",
        "sample", "dummy", "replace_me"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x+", v):
        return True
    return False

def validate_hf_token(tok: str) -> bool:
    if not tok or is_placeholder(tok):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", tok):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {tok}"},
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
    try:
        findings = []
        if "hf_" in TOKEN:
            findings.append(("huggingface_token", TOKEN))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "huggingface_token":
                ok = validate_hf_token(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()