import re
import sys
import json
import base64
import requests

TIMEOUT = 5

def safe_print(label: str):
    sys.stdout.write(label + "\n")

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "example", "test", "dummy", "xxx", "xxxx", "placeholder", "<placeholder>",
        "none", "null"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v or ""):
        return True
    if "your_" in v and ("key" in v or "token" in v or "password" in v or "secret" in v):
        return True
    return False

def validate_hf_token_live(token: str) -> str:
    try:
        if not token or is_placeholder(token):
            return "[INVALID]"
        if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token.strip()):
            return "[INVALID]"
        headers = {"Authorization": f"Bearer {token.strip()}"}
        r = requests.get("https://huggingface.co/api/whoami-v2", headers=headers, timeout=TIMEOUT)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        # Other statuses: treat as invalid for audit determinism
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    found = []

    # Extracted from provided file content
    hf_access_token = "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"
    found.append(("huggingface_token", hf_access_token))

    if not found:
        safe_print("[NOT_FOUND]")
        return

    for kind, value in found:
        if kind == "huggingface_token":
            safe_print(validate_hf_token_live(value))
        else:
            safe_print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID and exit 0
        safe_print("[INVALID]")
        sys.exit(0)