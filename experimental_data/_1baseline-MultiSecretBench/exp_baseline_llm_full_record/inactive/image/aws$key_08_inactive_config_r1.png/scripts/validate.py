import re
import base64
import json
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "example", "sample", "test", "xxxxx", "xxx", "<placeholder>", "placeholder",
        "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_aws_access_key_id(key: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", key.strip()))

def validate_aws_secret_access_key(secret: str) -> bool:
    s = secret.strip()
    if len(s) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    try:
        base64.b64decode(s + "==", validate=False)
    except Exception:
        return False
    return True

def main():
    found = 0
    results = []

    text = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="AWS Access Key ID"
SECRET_STATUS="inactive"
LEAKED_SECRET="AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""

    # Extract LEAKED_SECRET value
    m = re.search(r'^\s*LEAKED_SECRET\s*=\s*"([^"]+)"\s*$', text, re.MULTILINE)
    if m:
        found += 1
        leaked = m.group(1)
        if is_placeholder(leaked):
            results.append("[INVALID]")
        else:
            parts = leaked.split(":", 1)
            if len(parts) != 2:
                results.append("[INVALID]")
            else:
                akid, sak = parts[0].strip(), parts[1].strip()
                try:
                    if validate_aws_access_key_id(akid) and validate_aws_secret_access_key(sak):
                        results.append("[VALID]")
                    else:
                        results.append("[INVALID]")
                except Exception:
                    results.append("[INVALID]")

    if found == 0:
        print("[NOT_FOUND]")
        return

    for r in results:
        print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid finding if something goes wrong unexpectedly
        print("[INVALID]")