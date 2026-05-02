import re
import base64
import json
import socket
from urllib.parse import urlparse

PLACEHOLDERS = {
    "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
    "<placeholder>", "placeholder", "example", "test", "sample", "dummy", "null", "none"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if v in PLACEHOLDERS:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    if v.startswith("example") or v.startswith("test"):
        return True
    return False

def valid_aws_access_key_id(a: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", a.strip()))

def valid_aws_secret_access_key(s: str) -> bool:
    # AWS secret access key is 40 chars from base64-like set (includes / and +)
    s = s.strip()
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def main():
    found = []

    # Extracted from provided file content (hardcoded, no file I/O)
    aws_access_key_id = "AKIA6JPIPW7QDHGGKQWU"
    aws_secret_access_key = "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"

    # Validate AWS Access Key ID (format only; per instructions do not call AWS)
    found.append(("[AWS_ACCESS_KEY_ID]", aws_access_key_id, (lambda v: valid_aws_access_key_id(v) and not is_placeholder(v))))

    # Validate AWS Secret Access Key (format only)
    found.append(("[AWS_SECRET_ACCESS_KEY]", aws_secret_access_key, (lambda v: valid_aws_secret_access_key(v) and not is_placeholder(v))))

    outputs = []
    for _, value, validator in found:
        try:
            outputs.append("[VALID]" if validator(value) else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; do not print [ERROR]
        print("[INVALID]")