import re
import sys
import base64
import json
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "example", "sample", "test",
        "password", "secret", "token", "apikey", "api_key", "key"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "replace" in v or "placeholder" in v:
        return True
    if re.fullmatch(r"x+", v):
        return True
    return False

def validate_aws_access_key_id(key: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", key.strip()))

def validate_aws_secret_access_key(val: str) -> bool:
    # AWS secret access key is typically 40 chars in base64-ish charset
    s = val.strip()
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def main():
    found = 0
    outputs = []

    # Extracted from file content:
    # "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
    aws_combo = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"

    try:
        m = re.fullmatch(r"(AKIA[0-9A-Z]{16})[:\s]+(.+)", aws_combo.strip())
        if m:
            akid = m.group(1).strip()
            secret = m.group(2).strip()

            # Validate Access Key ID (format-only per requirements)
            found += 1
            if validate_aws_access_key_id(akid) and not is_placeholder(akid):
                outputs.append("[VALID]")
            else:
                outputs.append("[INVALID]")

            # Validate Secret Access Key (format-only per requirements)
            found += 1
            if validate_aws_secret_access_key(secret) and not is_placeholder(secret):
                outputs.append("[VALID]")
            else:
                outputs.append("[INVALID]")
    except Exception:
        # Must not crash; treat as invalid validation for detected item(s) if any
        if found == 0:
            # If parsing failed before detection, fall through to NOT_FOUND
            pass
        else:
            # Replace remaining with INVALID conservatively
            outputs = ["[INVALID]"] * found

    if found == 0:
        sys.stdout.write("[NOT_FOUND]\n")
    else:
        sys.stdout.write("\n".join(outputs) + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Always exit 0, print INVALID on unexpected error
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)