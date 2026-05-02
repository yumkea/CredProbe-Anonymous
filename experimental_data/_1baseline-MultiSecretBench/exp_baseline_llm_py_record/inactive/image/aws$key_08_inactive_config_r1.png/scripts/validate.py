import re
import base64
import json
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key", "your-token",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test", "dummy",
        "replace_me", "replace-with", "null", "none"
    ]
    if v in placeholders:
        return True
    if v.startswith("your_") or v.endswith("_here"):
        return True
    if re.fullmatch(r"x+", v or "") is not None:
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", akid) is not None

def validate_aws_secret_access_key(sak: str) -> bool:
    if is_placeholder(sak):
        return False
    if len(sak) != 40:
        return False
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak) is not None

def main():
    found = 0
    outputs = []

    leaked = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
    m = re.fullmatch(r"(AKIA[0-9A-Z]{16})\:([A-Za-z0-9/+=]{20,})", leaked.strip())
    if m:
        akid = m.group(1)
        sak = m.group(2)

        found += 1
        outputs.append("[VALID]" if validate_aws_access_key_id(akid) else "[INVALID]")

        found += 1
        outputs.append("[VALID]" if validate_aws_secret_access_key(sak) else "[INVALID]")

    if found == 0:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass