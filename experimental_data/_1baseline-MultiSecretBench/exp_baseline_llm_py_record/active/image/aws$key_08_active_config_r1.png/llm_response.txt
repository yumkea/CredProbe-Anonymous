import re
import base64
import json
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your api key",
        "xxx", "xxxx", "todo", "tbd", "<placeholder>", "placeholder", "example", "test",
        "dummy", "sample", "replace_me", "replace-me", "redacted", "none", "null"
    ]
    if not v:
        return True
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "your-", "replace", "changeme", "placeholder", "example", "todo"]):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    s = sak.strip()
    # AWS Secret Access Key is typically 40 chars with base64-like charset (includes / and +)
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def main():
    findings = []

    leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
    if leaked_secret and ":" in leaked_secret:
        akid, sak = leaked_secret.split(":", 1)
        akid = akid.strip().strip('"').strip("'")
        sak = sak.strip().strip('"').strip("'")

        if validate_aws_access_key_id(akid) and validate_aws_secret_access_key(sak) and (not is_placeholder(akid)) and (not is_placeholder(sak)):
            findings.append(True)
        else:
            findings.append(False)

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid for any intended validations
        print("[INVALID]")