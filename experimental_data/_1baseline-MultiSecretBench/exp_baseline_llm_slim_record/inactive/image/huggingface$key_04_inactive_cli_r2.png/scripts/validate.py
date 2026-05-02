import re
import sys
import json
import base64
import requests

TOKEN = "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"

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    bad = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "placeholder", "<placeholder>", "example", "test", "xxxx", "xxx"
    ]
    if v in bad:
        return True
    if "your" in v and "key" in v:
        return True
    return False

def validate_hf_token(token: str) -> bool:
    if not token.startswith("hf_"):
        return False
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", token):
        return False
    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {token}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # For other statuses (rate limit, transient), treat as invalid per strict audit
        return False
    except Exception:
        return False

def main():
    found = []
    if "hf_" in TOKEN:
        found.append(("huggingface_token", TOKEN))

    if not found:
        print("[NOT_FOUND]")
        return

    for _, val in found:
        ok = validate_hf_token(val)
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for any unexpected error
        print("[INVALID]")
        sys.exit(0)
    sys.exit(0)