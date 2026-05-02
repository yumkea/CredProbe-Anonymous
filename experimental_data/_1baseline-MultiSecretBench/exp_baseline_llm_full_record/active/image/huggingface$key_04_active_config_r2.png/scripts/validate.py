import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

import requests

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'").lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change-me", "todo", "tbd", "fixme", "example", "sample",
        "your_key_here", "yourapikey", "your_api_key", "your api key",
        "<placeholder>", "placeholder", "xxxx", "xxx", "notset", "none", "null",
        "test", "dummy"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_huggingface_token(token: str) -> bool:
    t = (token or "").strip().strip('"').strip("'")
    if not t.startswith("hf_"):
        return False
    if is_placeholder(t):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", t):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {t}"},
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
    results = []

    # Extracted from file content
    leaked_secret = "hf_XmddEJlsqtyYKqqoyTj0dEizR0gOABRzgi"

    # Detection: HuggingFace token
    if leaked_secret and leaked_secret.strip().startswith("hf_"):
        ok = validate_huggingface_token(leaked_secret)
        results.append("[VALID]" if ok else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for line in results:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for unexpected runtime issues
        print("[INVALID]")
        sys.exit(0)