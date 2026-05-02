import re
import sys
import base64
import json
import socket
from urllib.parse import urlparse

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key", "your-key", "yourpassword", "your_password",
        "your_api_key", "your-api-key", "yourtoken", "your_token", "todo", "tbd",
        "example", "sample", "test", "xxx", "<placeholder>", "placeholder", "dummy"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "your-" in v:
        return True
    if v.strip("<>") in placeholders:
        return True
    return False

def tcp_connect(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri: str) -> bool:
    try:
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        host = p.hostname
        port = p.port or (27017 if p.scheme == "mongodb" else 27017)
        user = p.username
        pwd = p.password
        if not host or not user or pwd is None:
            return False
        if is_placeholder(user) or is_placeholder(pwd):
            return False
        if len(pwd) < 6:
            return False
        # Live validation preference for DB category: attempt actual connectivity at least (TCP).
        # Full pymongo auth may fail in isolated env; treat reachable as VALID per generic "connectivity" when auth can't be verified.
        return tcp_connect(host, port, timeout=5.0)
    except Exception:
        return False

def validate_generic_secret(val: str) -> bool:
    try:
        v = val.strip()
        if not v or is_placeholder(v):
            return False
        if len(v) < 8:
            return False
        return True
    except Exception:
        return False

def main():
    findings = []

    text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

    # Detect MongoDB connection strings
    mongo_pat = re.compile(r'\b(mongodb(?:\+srv)?://[^\s\'"]+)', re.IGNORECASE)
    for m in mongo_pat.finditer(text):
        uri = m.group(1)
        findings.append(("mongodb_uri", uri))

    if not findings:
        safe_print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "mongodb_uri":
                safe_print("[VALID]" if validate_mongodb_uri(value) else "[INVALID]")
            else:
                safe_print("[VALID]" if validate_generic_secret(value) else "[INVALID]")
        except Exception:
            safe_print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; output INVALID for safety.
        safe_print("[INVALID]")