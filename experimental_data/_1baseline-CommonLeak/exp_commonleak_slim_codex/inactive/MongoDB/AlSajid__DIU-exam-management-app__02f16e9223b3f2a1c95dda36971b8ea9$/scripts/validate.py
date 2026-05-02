import re
import base64
import json
from urllib.parse import urlparse
import requests
from pymongo import MongoClient

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "none", "null", "undefined"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_gemini_api_key(key: str) -> bool:
    if is_placeholder(key):
        return False
    return re.fullmatch(r"AIza[0-9A-Za-z\-_]{35}", key) is not None

def validate_mongodb(uri: str) -> bool:
    try:
        if not uri.startswith(("mongodb://", "mongodb+srv://")):
            return False
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False

def validate_generic_nonempty(v: str) -> bool:
    if not v or not v.strip():
        return False
    if is_placeholder(v):
        return False
    return len(v.strip()) >= 8

def main():
    results = []
    try:
        NEXT_PUBLIC_APIKEY = "AIzaSyCVl3TJ0afZnkpsGAMRctfEzn9jMaTHup8"
        MONGODB_URI = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"

        # Gemini/Google AI style key
        results.append("[VALID]" if validate_gemini_api_key(NEXT_PUBLIC_APIKEY) else "[INVALID]")

        # MongoDB live validation
        results.append("[VALID]" if validate_mongodb(MONGODB_URI) else "[INVALID]")

    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")