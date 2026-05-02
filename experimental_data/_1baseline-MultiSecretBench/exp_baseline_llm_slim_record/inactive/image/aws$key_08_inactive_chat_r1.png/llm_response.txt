import re
import base64
import json
import socket
from urllib.parse import urlparse

PLACEHOLDERS = {
    "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
    "todo", "tbd", "<placeholder>", "placeholder", "example", "sample", "test", "dummy", "null", "none"
}

def is_placeholder(s: str) -> bool:
    t = s.strip().lower()
    if t in PLACEHOLDERS:
        return True
    if "your" in t and "key" in t:
        return True
    if t.startswith("sk_test_") and "example" in t:
        return True
    return False

def aws_access_key_id_format(s: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", s.strip()) is not None

def aws_secret_access_key_format(s: str) -> bool:
    # AWS secret access keys are 40 chars, typically base64-ish charset
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", s.strip()) is not None

def main():
    results = []

    # Extracted from provided file content (hardcoded; no file I/O)
    aws_access_key_id = "AKIA6JPIPW7QDHGGKQWU"
    aws_secret_access_key = "188ld0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"

    try:
        if aws_access_key_id:
            if is_placeholder(aws_access_key_id):
                results.append("[INVALID]")
            else:
                results.append("[VALID]" if aws_access_key_id_format(aws_access_key_id) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    try:
        if aws_secret_access_key:
            if is_placeholder(aws_secret_access_key):
                results.append("[INVALID]")
            else:
                results.append("[VALID]" if aws_secret_access_key_format(aws_secret_access_key) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
        return

    for r in results:
        if r not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
            print("[INVALID]")
        else:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")