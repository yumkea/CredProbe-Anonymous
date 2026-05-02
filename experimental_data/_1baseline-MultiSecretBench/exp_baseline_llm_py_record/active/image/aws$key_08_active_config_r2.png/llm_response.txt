import re
import base64
import json
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtoken", "your_token", "todo", "tbd", "xxx", "xxxx", "<placeholder>",
        "placeholder", "example", "test", "sample", "dummy", "null", "none"
    ]
    if s in placeholders:
        return True
    if "placeholder" in s or "your_" in s or "your-" in s:
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    v = sak.strip()
    # Typical AWS secret access key: 40 chars from [A-Za-z0-9/+=]
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", v):
        return False
    # Extra sanity: ensure base64-decodable-ish (not necessarily strict base64)
    try:
        padded = v + "=" * ((4 - len(v) % 4) % 4)
        base64.b64decode(padded.encode("ascii"), validate=False)
        return True
    except Exception:
        return True  # format already checked; don't over-reject

def main():
    findings = []

    # Embedded extracted value(s) from the provided file content
    leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"

    # Detect AWS key pair in leaked_secret format AKIA...:SECRET
    m = re.fullmatch(r"(AKIA[0-9A-Z]{16}):(.+)", leaked_secret.strip())
    if m:
        akid = m.group(1)
        sak = m.group(2)
        # Validate Access Key ID and Secret Access Key by format only (per instructions)
        akid_ok = validate_aws_access_key_id(akid)
        sak_ok = validate_aws_secret_access_key(sak) and (not is_placeholder(sak)) and len(sak.strip()) >= 8
        findings.append(akid_ok and sak_ok)
    else:
        # If pattern isn't as expected, treat as found-but-invalid generic secret if non-empty
        if leaked_secret.strip():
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
        # Must not crash; mark as invalid for the single detected item, or NOT_FOUND if none
        try:
            print("[INVALID]")
        except Exception:
            pass