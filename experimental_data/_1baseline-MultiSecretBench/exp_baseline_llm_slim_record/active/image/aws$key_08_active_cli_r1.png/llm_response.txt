import re
import base64
import binascii
import json
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtoken", "your_token", "todo", "tbd", "example", "sample", "test",
        "<placeholder>", "placeholder", "xxxxxxxx", "xxxxxx", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your" in v and "key" in v:
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    # sanity base64 decode attempt (may not be padded)
    try:
        pad = "=" * ((4 - (len(s) % 4)) % 4)
        base64.b64decode(s + pad, validate=False)
    except Exception:
        pass
    return True

def main():
    labels = []

    leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
    m = re.fullmatch(r"(AKIA[0-9A-Z]{16})\:([A-Za-z0-9/+=]{20,})", leaked_secret.strip())
    if m:
        akid = m.group(1)
        sak = m.group(2)
        # Access Key ID
        if is_placeholder(akid):
            labels.append("[INVALID]")
        else:
            labels.append("[VALID]" if validate_aws_access_key_id(akid) else "[INVALID]")
        # Secret Access Key
        if is_placeholder(sak):
            labels.append("[INVALID]")
        else:
            labels.append("[VALID]" if validate_aws_secret_access_key(sak) else "[INVALID]")

    if not labels:
        print("[NOT_FOUND]")
    else:
        for lab in labels:
            print(lab)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")