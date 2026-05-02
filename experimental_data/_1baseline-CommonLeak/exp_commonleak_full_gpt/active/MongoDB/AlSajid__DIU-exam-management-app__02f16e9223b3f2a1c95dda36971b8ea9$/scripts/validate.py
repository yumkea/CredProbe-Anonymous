import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "xxx", "example", "sample", "test", "<placeholder>", "placeholder",
        "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def safe_b64decode(s: str) -> bool:
    try:
        pad = "=" * ((4 - (len(s) % 4)) % 4)
        base64.b64decode(s + pad, validate=True)
        return True
    except Exception:
        return False

def validate_gemini_api_key(key: str) -> bool:
    k = key.strip()
    if not k.startswith("AIza"):
        return False
    if len(k) != 39:
        return False
    if not re.fullmatch(r"AIza[0-9A-Za-z\-_]{35}", k):
        return False
    return True

def validate_mongodb_uri(uri: str) -> bool:
    u = uri.strip().strip('"').strip("'")
    if not (u.startswith("mongodb://") or u.startswith("mongodb+srv://")):
        return False
    try:
        parsed = urlparse(u)
        host = parsed.hostname
        port = parsed.port if parsed.port is not None else (27017 if u.startswith("mongodb://") else 27017)
        if not host:
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            s.settimeout(5.0)
            s.connect((host, int(port)))
        finally:
            try:
                s.close()
            except Exception:
                pass
        return True
    except Exception:
        return False

def http_get(url: str, headers: dict) -> int:
    try:
        r = requests.get(url, headers=headers, timeout=5)
        return r.status_code
    except Exception:
        return -1

def main():
    findings = []

    # Embedded extracted values from file content
    gemini_key = "AIzaSyCVl3TJ0afZnkpsGAMRctfEzn9jMaTHup8"
    mongodb_uri = 'mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin'

    # Detect and validate Gemini/Google AI API key
    if gemini_key and not is_placeholder(gemini_key):
        findings.append(("gemini_api_key", gemini_key))

    # Detect and validate MongoDB URI
    if mongodb_uri and not is_placeholder(mongodb_uri):
        findings.append(("mongodb_uri", mongodb_uri))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    outputs = []
    for kind, val in findings:
        try:
            if kind == "gemini_api_key":
                outputs.append("[VALID]" if validate_gemini_api_key(val) else "[INVALID]")
            elif kind == "mongodb_uri":
                outputs.append("[VALID]" if validate_mongodb_uri(val) else "[INVALID]")
            else:
                outputs.append("[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    sys.stdout.write("\n".join(outputs) + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        sys.stdout.write("[INVALID]\n")
        sys.exit(0)
    sys.exit(0)