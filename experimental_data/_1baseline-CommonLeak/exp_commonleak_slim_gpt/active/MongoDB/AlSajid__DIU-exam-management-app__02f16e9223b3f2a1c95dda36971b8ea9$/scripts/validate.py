import re
import json
import base64
import socket
from urllib.parse import urlparse

import requests

def safe_print(label):
    if label not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        label = "[INVALID]"
    print(label)

PLACEHOLDER_RE = re.compile(r"^(?:x{3,}|your[_-]?(?:api|access)?[_-]?key(?:[_-]?here)?|changeme|change[_-]?me|todo|tbd|null|none|example|test|sample|placeholder|<.*?>)$", re.I)

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'")
    if not v:
        return True
    if PLACEHOLDER_RE.match(v):
        return True
    return False

def validate_google_api_key_format(key: str) -> bool:
    k = (key or "").strip().strip('"').strip("'")
    # Typical Google API key: AIza + 35 chars (total 39), allowed: [A-Za-z0-9_-]
    return bool(re.fullmatch(r"AIza[0-9A-Za-z\-_]{35}", k))

def validate_mongodb_uri_live(uri: str, timeout_s: float = 5.0) -> bool:
    try:
        from pymongo import MongoClient
    except Exception:
        return False
    u = (uri or "").strip().strip('"').strip("'")
    if not u.startswith("mongodb://") and not u.startswith("mongodb+srv://"):
        return False
    try:
        client = MongoClient(u, serverSelectionTimeoutMS=int(timeout_s * 1000), connectTimeoutMS=int(timeout_s * 1000), socketTimeoutMS=int(timeout_s * 1000))
        client.admin.command("ping")
        try:
            client.close()
        except Exception:
            pass
        return True
    except Exception:
        try:
            client.close()
        except Exception:
            pass
        return False

def main():
    found = []

    # Extracted values from provided file content (hardcoded; no file I/O)
    google_api_key = "AIzaSyCVl3TJ0afZnkpsGAMRctfEzn9jMaTHup8"

    # The MONGODB_URI line appears malformed; still attempt to extract a plausible mongodb URI substring.
    mongodb_line = 'MONGODB_URI="known_key": "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin'
    m = re.search(r'(mongodb\+srv://[^\s"\'<>]+|mongodb://[^\s"\'<>]+)', mongodb_line)
    mongodb_uri = m.group(1) if m else None

    # Detect & validate
    if validate_google_api_key_format(google_api_key):
        found.append(("gcp_api_key", google_api_key))
    else:
        # It is present but format invalid -> treat as found for reporting
        found.append(("gcp_api_key", google_api_key))

    if mongodb_uri:
        found.append(("mongodb_uri", mongodb_uri))

    if not found:
        safe_print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "gcp_api_key":
                if is_placeholder(value):
                    safe_print("[INVALID]")
                else:
                    safe_print("[VALID]" if validate_google_api_key_format(value) else "[INVALID]")
            elif kind == "mongodb_uri":
                if is_placeholder(value):
                    safe_print("[INVALID]")
                else:
                    safe_print("[VALID]" if validate_mongodb_uri_live(value, timeout_s=5.0) else "[INVALID]")
            else:
                safe_print("[INVALID]")
        except Exception:
            safe_print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID on any unexpected error
        safe_print("[INVALID]")