import re
import base64
import json
from urllib.parse import urlparse
import requests
from pymongo import MongoClient

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none"
    }
    return s in placeholders or "your_" in s or "placeholder" in s

def validate_gemini_key(key: str) -> bool:
    return bool(re.fullmatch(r"AIza[0-9A-Za-z\-_]{35}", key))

def validate_mongodb_uri(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.netloc:
            return False
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False

def main():
    labels = []

    try:
        gemini_key = "AIzaSyCVl3TJ0afZnkpsGAMRctfEzn9jMaTHup8"
        if gemini_key:
            labels.append("[VALID]" if validate_gemini_key(gemini_key) else "[INVALID]")
    except Exception:
        labels.append("[INVALID]")

    try:
        mongodb_uri = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
        if mongodb_uri:
            if is_placeholder(mongodb_uri):
                labels.append("[INVALID]")
            else:
                labels.append("[VALID]" if validate_mongodb_uri(mongodb_uri) else "[INVALID]")
    except Exception:
        labels.append("[INVALID]")

    if not labels:
        print("[NOT_FOUND]")
    else:
        for l in labels:
            print(l)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")