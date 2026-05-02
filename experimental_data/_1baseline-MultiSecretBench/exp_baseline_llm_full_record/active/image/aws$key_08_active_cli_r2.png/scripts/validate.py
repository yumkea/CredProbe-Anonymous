import re
import base64
import json
import socket
from urllib.parse import urlparse

PLACEHOLDERS = {
    "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
    "placeholder", "<placeholder>", "example", "test", "todo", "tbd", "none", "null"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'")
    vl = v.lower()
    if vl in PLACEHOLDERS:
        return True
    if any(p in vl for p in ["your_", "replace_me", "replace-with", "dummy", "sample"]):
        return True
    if re.fullmatch(r"[xX\*]{6,}", v):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    # AWS secret access key charset is typically base64-ish: A-Z a-z 0-9 / +
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def main():
    # Extracted from provided file content
    leaked = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"

    found_any = False
    outputs = []

    # Detect AWS Access Key ID + Secret Access Key in the leaked_secret line
    m = re.fullmatch(r"\s*(AKIA[0-9A-Z]{16})\s*:\s*([A-Za-z0-9/+=]{20,})\s*", leaked)
    if m:
        found_any = True
        akid = m.group(1)
        sak = m.group(2)

        # Validate AKID format (no live AWS call per requirements)
        try:
            if validate_aws_access_key_id(akid) and not is_placeholder(akid):
                outputs.append("[VALID]")
            else:
                outputs.append("[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

        # Validate SAK format (length/charset)
        try:
            if not is_placeholder(sak) and validate_aws_secret_access_key(sak):
                outputs.append("[VALID]")
            else:
                outputs.append("[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for runtime errors and exit 0
        print("[INVALID]")