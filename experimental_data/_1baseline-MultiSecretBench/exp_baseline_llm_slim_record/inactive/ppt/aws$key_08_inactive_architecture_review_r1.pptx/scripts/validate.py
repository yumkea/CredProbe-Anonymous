import re
import base64
import json
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "sample", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def valid_aws_access_key_id(akid: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()) is not None

def valid_aws_secret_access_key(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", s) is not None

def main():
    outputs = []

    # Extracted from provided file content
    credential_line = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
    parts = credential_line.split(":", 1)
    aws_access_key_id = parts[0].strip() if len(parts) > 0 else ""
    aws_secret_access_key = parts[1].strip() if len(parts) > 1 else ""

    found_any = False

    # Validate AWS Access Key ID (format check only per instructions)
    if aws_access_key_id:
        found_any = True
        if is_placeholder(aws_access_key_id):
            outputs.append("[INVALID]")
        else:
            outputs.append("[VALID]" if valid_aws_access_key_id(aws_access_key_id) else "[INVALID]")

    # Validate AWS Secret Access Key (format check only per instructions)
    if aws_secret_access_key:
        found_any = True
        if is_placeholder(aws_secret_access_key):
            outputs.append("[INVALID]")
        else:
            outputs.append("[VALID]" if valid_aws_secret_access_key(aws_secret_access_key) else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; on any unexpected error, mark invalid and exit 0.
        try:
            print("[INVALID]")
        except Exception:
            pass