import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

import requests


def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'")
    if not v:
        return True
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key", "your_api_key", "your-token", "your_token",
        "yourpassword", "your_password", "todo", "tbd", "example", "sample", "test",
        "<placeholder>", "{placeholder}", "placeholder", "xxxx", "xxx", "redacted", "replace_me"
    ]
    if low in placeholders:
        return True
    if any(p in low for p in ["your_key_here", "your_api_key_here", "your_token_here", "replace with", "fill in"]):
        return True
    return False


def validate_huggingface_token(tok: str) -> bool:
    if is_placeholder(tok):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", tok.strip()):
        return False
    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {tok.strip()}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False


def main():
    found = []

    # Extracted from provided file content
    leaked_secret = "hf_XmddEJlsqtyYKqqoyTj0dEizR0gOABRzgi"

    # Detect HuggingFace token
    if leaked_secret and leaked_secret.startswith("hf_"):
        found.append(("huggingface_token", leaked_secret))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in found:
        try:
            if kind == "huggingface_token":
                ok = validate_huggingface_token(value)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; output INVALID for unexpected issues, but keep exit code 0.
        sys.stdout.write("[INVALID]\n")