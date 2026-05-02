import re
import sys
import base64
import json
import socket
from urllib.parse import urlparse

import requests


def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'")
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "placeholder", "<placeholder>", "example", "test", "dummy", "xxx", "xxxx"
    ]
    if low in placeholders:
        return True
    if re.fullmatch(r"x{3,}", low or ""):
        return True
    if "example" in low and len(low) <= 32:
        return True
    return False


def validate_huggingface_token(token: str) -> str:
    token = token.strip()
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", token):
        return "[INVALID]"
    if is_placeholder(token):
        return "[INVALID]"
    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {token}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def main():
    found_any = False
    outputs = []

    # Extracted from provided file content
    hf_token = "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"

    # Validate Hugging Face token
    found_any = True
    outputs.append(validate_huggingface_token(hf_token))

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            sys.stdout.write(line + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat unexpected errors as invalid result for at least one finding.
        print("[INVALID]")