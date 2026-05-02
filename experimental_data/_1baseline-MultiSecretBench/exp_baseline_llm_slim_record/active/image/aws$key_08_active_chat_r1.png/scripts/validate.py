import re
import base64
import binascii
import json
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your_secret", "your-secret", "yourtoken", "your_token",
        "todo", "tbd", "xxx", "example", "sample", "test", "<placeholder>", "placeholder",
        "null", "none", "n/a"
    ]
    if v in placeholders:
        return True
    if "example" in v or "placeholder" in v:
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    # AWS secret access keys are typically base64-like with +/=
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def main():
    found_any = False
    outputs = []

    try:
        # Extracted from provided file content
        aws_access_key_id = "AKIA6JPIPW7QDHGGKQWU"
        aws_secret_access_key = "ItFY/G+Vp8/dDJypKKMtbCY1Cb"

        # The text shows "AKIA...:188ld0sy64wflW" which looks like a non-secret suffix; ignore as ambiguous.
        # Validate AWS Access Key ID (format check only)
        found_any = True
        outputs.append("[VALID]" if validate_aws_access_key_id(aws_access_key_id) else "[INVALID]")

        # Validate AWS Secret Access Key (format check only)
        found_any = True
        if is_placeholder(aws_secret_access_key):
            outputs.append("[INVALID]")
        else:
            outputs.append("[VALID]" if validate_aws_secret_access_key(aws_secret_access_key) else "[INVALID]")

    except Exception:
        # Must not crash; print INVALID for any detected item if something went wrong
        if found_any:
            # If we had already found something, ensure at least one output exists
            if not outputs:
                outputs = ["[INVALID]"]
        else:
            outputs = ["[NOT_FOUND]"]

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        if line not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
            line = "[INVALID]"
        print(line)

if __name__ == "__main__":
    main()