import re
import base64
import json
import socket
from urllib.parse import urlparse

FILE_TEXT = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key", "todo", "tbd",
    "placeholder", "<placeholder>", "example", "test", "dummy", "xxxx", "xxx", "redacted"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if any(p in v for p in ["your ", "your_", "replace", "changeme", "placeholder", "example"]):
        return True
    return False

def valid_aws_access_key_id(a: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", a.strip()))

def valid_aws_secret_access_key(s: str) -> bool:
    # AWS secret access keys are typically 40 chars from base64-like charset
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s.strip()))

def main():
    outputs = []

    try:
        # Detect pattern: AKIA...:SECRET
        for m in re.finditer(r"\b(AKIA[0-9A-Z]{16})\s*:\s*([A-Za-z0-9/+=]{20,60})\b", FILE_TEXT):
            akid = m.group(1)
            secret = m.group(2)

            # Validate access key id
            if is_placeholder(akid):
                outputs.append("[INVALID]")
            else:
                outputs.append("[VALID]" if valid_aws_access_key_id(akid) else "[INVALID]")

            # Validate secret access key (format only)
            if is_placeholder(secret):
                outputs.append("[INVALID]")
            else:
                outputs.append("[VALID]" if valid_aws_secret_access_key(secret) else "[INVALID]")

    except Exception:
        # Must not crash; mark as invalid signal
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
        # Always exit 0; print invalid on any unexpected failure
        print("[INVALID]")