import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtoken", "your_token", "todo", "tbd", "xxx", "xxxxx", "<placeholder>",
        "example", "test", "sample", "dummy", "replace_me", "replace-me"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "replace" in v or "placeholder" in v:
        return True
    return False

def validate_hf_token(token: str) -> bool:
    if not token.startswith("hf_") or len(token) < 20 or is_placeholder(token):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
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
    outputs = []

    # Embedded detected secret from provided file content
    hf_token = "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"
    if hf_token and hf_token.startswith("hf_"):
        ok = validate_hf_token(hf_token)
        outputs.append("[VALID]" if ok else "[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark as invalid for any unexpected error.
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)