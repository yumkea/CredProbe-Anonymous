import re
import base64
import json
import socket
from urllib.parse import urlparse, parse_qs

import requests

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'")
    if not v:
        return True
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key", "your_api_key", "yourapikey", "your_token",
        "yourpassword", "password", "pass", "secret", "token", "apikey",
        "todo", "tbd", "fixme", "example", "sample", "dummy", "test", "xxx",
        "<placeholder>", "<your", "replace_me", "replace-this"
    ]
    if any(p in low for p in placeholders) and len(v) <= 32:
        return True
    if v in ("***", "****", "********", "null", "none"):
        return True
    return False

def validate_google_api_key_format(key: str) -> bool:
    k = key.strip()
    # Common Google API key format is 39 chars starting with AIza
    return bool(re.fullmatch(r"AIza[0-9A-Za-z\-_]{35}", k))

def validate_mongodb_uri_live(uri: str, timeout: float = 5.0) -> bool:
    try:
        import pymongo
        # serverSelectionTimeoutMS enforces timeout for initial selection
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=int(timeout * 1000), connectTimeoutMS=int(timeout * 1000), socketTimeoutMS=int(timeout * 1000))
        # read-only command
        client.admin.command("ping")
        return True
    except Exception:
        return False

def main():
    findings = []

    # Extracted values from file content
    google_api_key = "AIzaSyCVl3TJ0afZnkpsGAMRctfEzn9jMaTHup8"
    mongodb_uri = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"

    # Detect/validate Google API key (Gemini / Google AI Token category) - format check only
    if google_api_key and not is_placeholder(google_api_key):
        findings.append(("google_api_key", google_api_key))
    # Detect/validate MongoDB connection string (Database category) - live ping
    if mongodb_uri and not is_placeholder(mongodb_uri):
        findings.append(("mongodb_uri", mongodb_uri))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "google_api_key":
                ok = validate_google_api_key_format(value)
                print("[VALID]" if ok else "[INVALID]")
            elif kind == "mongodb_uri":
                ok = validate_mongodb_uri_live(value, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for any unexpected top-level error
        print("[INVALID]")