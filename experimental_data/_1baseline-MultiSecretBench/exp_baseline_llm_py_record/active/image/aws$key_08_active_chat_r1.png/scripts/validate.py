import re
import base64
import json

def is_placeholder(s: str) -> bool:
    s2 = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "sample", "dummy", "replace_me", "replace", "redacted"
    ]
    if s2 in placeholders:
        return True
    if "your_" in s2 and ("key" in s2 or "token" in s2 or "secret" in s2 or "password" in s2):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    sak = sak.strip()
    if len(sak) != 40:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak))

def main():
    outputs = []

    # Extracted from provided file content
    aws_access_key_id = "AKIA6JPIPW7QDHGGKQWU"
    aws_secret_access_key = "188ld0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"

    # Validate AWS Access Key ID (format only)
    try:
        if not is_placeholder(aws_access_key_id) and validate_aws_access_key_id(aws_access_key_id):
            outputs.append("[VALID]")
        else:
            outputs.append("[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    # Validate AWS Secret Access Key (format only)
    try:
        if not is_placeholder(aws_secret_access_key) and validate_aws_secret_access_key(aws_secret_access_key):
            outputs.append("[VALID]")
        else:
            outputs.append("[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID for unexpected runtime issues
        print("[INVALID]")