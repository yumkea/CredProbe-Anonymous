import re
import base64
import json
import socket
from urllib.parse import urlparse

FILE_TEXT = """Quarterly Report
Project: ShadowForge
Secret Type: HTTP Basic Auth URL
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: http://testuser:TestPass124!@219.223.206.186:11451
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "your token here", "your_token_here", "yourpassword", "your_password",
        "placeholder", "<placeholder>", "xxx", "xxxx", "todo", "example", "test"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"[x\*]{3,}", v):
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or p.port is None:
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username) == 0 or len(p.password) == 0:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 8:
            return False
        return True
    except Exception:
        return False

def main():
    try:
        findings = []

        m = re.search(r"Credential:\s*(https?://[^\s]+)", FILE_TEXT, re.IGNORECASE)
        if m:
            url = m.group(1).strip()
            if re.search(r"://[^/\s]+:[^@/\s]+@", url):
                findings.append(("basic_auth_url", url))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            ok = False
            try:
                if kind == "basic_auth_url":
                    ok = validate_basic_auth_url(value)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()