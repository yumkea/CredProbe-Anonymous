import re
import sys
from urllib.parse import urlparse

import requests

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key", "your token",
        "todo", "tbd", "example", "sample", "test", "dummy", "placeholder", "<placeholder>",
        "xxxxxxxx", "xxx", "redacted"
    ]
    if not s:
        return True
    if any(p in s for p in placeholders):
        return True
    if re.fullmatch(r"[x\*]+", s or ""):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    import socket
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri: str) -> bool:
    # Live validation: connect and ping using pymongo
    try:
        from pymongo import MongoClient
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def detect_and_validate(text: str):
    results = []

    # MongoDB connection string detection (prefer under-reporting; require scheme mongodb or mongodb+srv)
    mongo_uris = set(re.findall(r'\bmongodb(?:\+srv)?://[^\s"\'<>`]+', text))
    for uri in mongo_uris:
        if is_placeholder(uri):
            results.append(False)
            continue

        # Basic parse sanity
        try:
            p = urlparse(uri)
            if p.scheme not in ("mongodb", "mongodb+srv"):
                continue
            host = p.hostname
            port = p.port or (27017 if p.scheme == "mongodb" else 27017)
            if not host:
                results.append(False)
                continue

            # If network unreachable, treat as INVALID (can't verify usability)
            if not tcp_check(host, port, timeout=5.0):
                results.append(False)
                continue

            results.append(validate_mongodb_uri(uri))
        except Exception:
            results.append(False)

    return results

def main():
    try:
        file_text = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="MongoDB Connection String"
SECRET_STATUS="inactive"
LEAKED_SECRET="mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
        results = detect_and_validate(file_text)
        if not results:
            sys.stdout.write("[NOT_FOUND]\n")
            return
        for ok in results:
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; mark as INVALID if something goes wrong overall
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()