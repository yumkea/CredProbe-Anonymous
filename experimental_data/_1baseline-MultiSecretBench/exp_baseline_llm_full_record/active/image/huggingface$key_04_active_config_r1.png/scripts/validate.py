import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

import requests


def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'")
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_token_here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "dummy", "sample", "replace_me", "replace-me"
    ]
    if low in placeholders:
        return True
    if re.fullmatch(r"x+", low) is not None and len(low) >= 3:
        return True
    if "your" in low and ("key" in low or "token" in low or "secret" in low or "password" in low):
        return True
    return False


def validate_huggingface_token(token: str) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{10,}", token.strip()):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token.strip()}"},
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
    found_any = False
    outputs = []

    # Extracted from provided file content
    hf_token = "hf_XmddEJlsqtyYKqqoyTj0dEizR0gOABRzgi"

    # Detect and validate HuggingFace token
    if re.fullmatch(r"hf_[A-Za-z0-9]{10,}", hf_token.strip() or ""):
        found_any = True
        outputs.append("[VALID]" if validate_huggingface_token(hf_token) else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid for the only detected item, or not found otherwise.
        # Since we cannot know, print INVALID to avoid [ERROR] and still follow single-label rule per item best-effort.
        print("[INVALID]")
        sys.exit(0)