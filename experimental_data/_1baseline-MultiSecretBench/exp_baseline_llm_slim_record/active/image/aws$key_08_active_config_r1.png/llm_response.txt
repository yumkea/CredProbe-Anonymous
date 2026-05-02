import re
import base64
import json
import socket
from urllib.parse import urlparse

def safe_print(label):
    if label not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        label = "[INVALID]"
    print(label)

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "xxx", "xxxx", "example", "test", "<placeholder>", "placeholder",
        "dummy", "sample", "replace_me", "replace-me"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["<", ">", "your_", "replace", "placeholder"]):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    akid = akid.strip()
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid))

def validate_aws_secret_access_key(sak: str) -> bool:
    sak = sak.strip()
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak):
        return False
    try:
        base64.b64decode(sak + "==", validate=False)
        return True
    except Exception:
        return False

def main():
    findings = []

    leaked = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
    # Detect AWS Access Key ID + Secret Access Key combined form
    m = re.fullmatch(r"(AKIA[0-9A-Z]{16}):([A-Za-z0-9/+=]{40})", leaked.strip())
    if m:
        akid, sak = m.group(1), m.group(2)
        if is_placeholder(akid) or is_placeholder(sak):
            findings.append(False)
            findings.append(False)
        else:
            findings.append(validate_aws_access_key_id(akid))
            findings.append(validate_aws_secret_access_key(sak))

    if not findings:
        safe_print("[NOT_FOUND]")
        return

    for ok in findings:
        safe_print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID for any unexpected error
        safe_print("[INVALID]")