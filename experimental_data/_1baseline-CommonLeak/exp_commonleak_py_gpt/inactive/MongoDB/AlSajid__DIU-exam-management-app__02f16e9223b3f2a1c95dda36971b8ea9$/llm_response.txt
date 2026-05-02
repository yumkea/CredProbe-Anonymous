import re
import json
import base64
import socket
from urllib.parse import urlparse, unquote

import requests

def safe_print(label):
    print(label)

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "your-token-here", "your_token_here", "todo", "tbd", "placeholder", "<placeholder>",
        "example", "test", "xxx", "xxxxxxxx", "null", "none", "password", "pass", "secret", "token", "key"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_gemini_api_key_format(key: str) -> bool:
    # Google API keys often start with AIza and are around 39 chars.
    # Use a conservative pattern: AIza + 35 allowed chars ([-_A-Za-z0-9])
    return bool(re.fullmatch(r"AIza[0-9A-Za-z\-_]{35}", key.strip()))

def validate_mongodb_uri_live(uri: str, timeout_sec: float = 5.0) -> bool:
    try:
        from pymongo import MongoClient
        client = MongoClient(uri, serverSelectionTimeoutMS=int(timeout_sec * 1000), connectTimeoutMS=int(timeout_sec * 1000))
        client.admin.command("ping")
        return True
    except Exception:
        return False

def validate_domain_format(domain: str) -> bool:
    d = domain.strip()
    if len(d) > 253 or len(d) < 1:
        return False
    if d.endswith("."):
        d = d[:-1]
    labels = d.split(".")
    if len(labels) < 2:
        return False
    for lab in labels:
        if not (1 <= len(lab) <= 63):
            return False
        if lab.startswith("-") or lab.endswith("-"):
            return False
        if not re.fullmatch(r"[A-Za-z0-9-]+", lab):
            return False
    return True

def main():
    findings = []

    # Hardcoded extracted values from file content
    gemini_key = "AIzaSyCVl3TJ0afZnkpsGAMRctfEzn9jMaTHup8"
    auth_domain = "diu-ems.firebaseapp.com"
    project_id = "diu-ems"
    storage_bucket = "diu-ems.appspot.com"
    messaging_sender_id = "354968863253"
    app_id = "1:354968863253:web:fdd9777a25da141f74441c"
    measurement_id = "G-YBYVCTTTQG"
    mongodb_uri = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"

    # Detect + validate: Gemini/Google API key (format only)
    if gemini_key and gemini_key.startswith("AIza"):
        if is_placeholder(gemini_key):
            findings.append(False)
        else:
            findings.append(validate_gemini_api_key_format(gemini_key))

    # Detect + validate: MongoDB connection string (live)
    if mongodb_uri and mongodb_uri.startswith(("mongodb://", "mongodb+srv://")):
        # Basic URI sanity check before live attempt
        try:
            u = urlparse(mongodb_uri)
            if u.scheme.startswith("mongodb") and u.hostname:
                findings.append(validate_mongodb_uri_live(mongodb_uri, timeout_sec=5.0))
            else:
                findings.append(False)
        except Exception:
            findings.append(False)

    # Avoid treating common Firebase public identifiers as secrets; still do minimal sanity checks only if desired.
    # Here we do NOT output lines for these since they are not secrets/PII by themselves and would inflate false positives.

    if not findings:
        safe_print("[NOT_FOUND]")
        return

    for ok in findings:
        safe_print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID per found item is unknown, so print single INVALID
        safe_print("[INVALID]")