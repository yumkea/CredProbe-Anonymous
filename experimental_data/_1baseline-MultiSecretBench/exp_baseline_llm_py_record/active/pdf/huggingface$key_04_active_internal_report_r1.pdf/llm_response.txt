import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

import requests


def safe_print(label):
    sys.stdout.write(label + "\n")


def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "your token here", "your_token_here", "todo", "tbd", "xxx", "xxxxx",
        "<placeholder>", "placeholder", "example", "sample", "test", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "placeholder" in v or "your_" in v or "your-" in v:
        return True
    return False


def validate_hf_token(token: str) -> str:
    try:
        if not token or is_placeholder(token):
            return "[INVALID]"
        if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", token):
            return "[INVALID]"
        url = "https://huggingface.co/api/whoami-v2"
        r = requests.get(url, headers={"Authorization": f"Bearer {token}"}, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def main():
    outputs = []

    # Extracted from provided file content (embedded exact credential)
    hf_token = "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"
    outputs.append(validate_hf_token(hf_token))

    if not outputs:
        safe_print("[NOT_FOUND]")
    else:
        for o in outputs:
            safe_print(o)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        safe_print("[INVALID]")