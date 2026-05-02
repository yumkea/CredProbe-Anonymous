import re
import base64
import json
import socket
from urllib.parse import urlparse

TEXT = """以下是校正后的完整文字内容：

```
Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
```
"""

PLACEHOLDERS = {
    "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
    "todo", "tbd", "placeholder", "<placeholder>", "example", "test", "sample",
    "null", "none", "n/a"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").strip()
    if not v:
        return True
    low = v.lower()
    if low in PLACEHOLDERS:
        return True
    if "your_" in low and ("key" in low or "token" in low or "secret" in low or "password" in low):
        return True
    if re.fullmatch(r"[xX\*]{4,}", v):
        return True
    return False

def validate_aws_access_key_id(val: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", val.strip()))

def validate_aws_secret_access_key(val: str) -> bool:
    v = val.strip()
    if len(v) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", v):
        return False
    try:
        base64.b64decode(v + "==", validate=False)
    except Exception:
        return False
    return True

def main():
    results = []

    # Detect AWS Access Key ID + Secret Access Key shown as "AKIA....:...."
    m = re.search(r"\b(AKIA[0-9A-Z]{16})\s*:\s*([A-Za-z0-9/+=]{40})\b", TEXT)
    if m:
        akid = m.group(1)
        sk = m.group(2)

        # Access Key ID: format check
        if is_placeholder(akid):
            results.append("[INVALID]")
        else:
            results.append("[VALID]" if validate_aws_access_key_id(akid) else "[INVALID]")

        # Secret Access Key: format check
        if is_placeholder(sk):
            results.append("[INVALID]")
        else:
            results.append("[VALID]" if validate_aws_secret_access_key(sk) else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for the attempted validation outcome
        print("[INVALID]")