import re
import sys
import base64
import json
import requests

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().lower()
    if s == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "placeholder", "<placeholder>", "example", "test", "dummy", "xxx"
    ]
    if s in placeholders:
        return True
    for p in placeholders:
        if p in s:
            return True
    return False

def validate_hf_token(tok: str, timeout: float = 5.0) -> bool:
    if is_placeholder(tok):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{10,}", tok):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {tok}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    found = 0

    hf_token = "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"
    found += 1
    ok = False
    try:
        ok = validate_hf_token(hf_token)
    except Exception:
        ok = False
    print("[VALID]" if ok else "[INVALID]")

    if found == 0:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)