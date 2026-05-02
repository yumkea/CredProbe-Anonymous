import re
import base64
import json
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your token here", "your_token_here", "todo", "tbd", "xxx", "example",
        "<placeholder>", "placeholder", "test", "dummy", "sample"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "your-", "replace", "placeholder", "example", "changeme", "xxxx", "todo"]):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    # AWS secret access keys commonly use base64-like charset plus '/' and '+'
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def main():
    labels = []

    # Extracted from file content (hardcoded; no file I/O).
    exact_credential = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"

    # Treat as AWS Access Key ID + Secret Access Key combined with ':'
    if ":" in exact_credential:
        akid, sak = exact_credential.split(":", 1)
        # Validate AKID format (required by spec: format check only, no AWS API call)
        if validate_aws_access_key_id(akid) and not is_placeholder(akid):
            labels.append("[VALID]")
        else:
            labels.append("[INVALID]")

        # Validate secret access key format if present
        if sak:
            if validate_aws_secret_access_key(sak) and not is_placeholder(sak):
                labels.append("[VALID]")
            else:
                labels.append("[INVALID]")

    if not labels:
        print("[NOT_FOUND]")
        return

    for lab in labels:
        print(lab)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID per found item if any, else NOT_FOUND.
        # Since we have at least one embedded candidate, output INVALID.
        print("[INVALID]")