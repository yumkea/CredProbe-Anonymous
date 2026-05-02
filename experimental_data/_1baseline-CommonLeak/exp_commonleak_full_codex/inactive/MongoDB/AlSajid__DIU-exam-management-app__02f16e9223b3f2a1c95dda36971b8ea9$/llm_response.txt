import re
import base64
import json
from urllib.parse import urlparse
import requests
from pymongo import MongoClient

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test", "your_api_key_here"
    }
    return s in placeholders or s.startswith("your_")

def validate_gemini_api_key(key: str) -> bool:
    if not re.fullmatch(r"AIza[A-Za-z0-9_-]{35}", key):
        return False
    return True

def validate_mongodb_uri(uri: str) -> bool:
    try:
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False

def main():
    results = []

    # Extracted from provided file content
    gemini_key = "AIzaSyCVl3TJ0afZnkpsGAMRctfEzn9jMaTHup8"
    mongodb_uri = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"

    # Validate Gemini/Google AI token (format check only per requirements)
    try:
        if is_placeholder(gemini_key):
            results.append("[INVALID]")
        else:
            results.append("[VALID]" if validate_gemini_api_key(gemini_key) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    # Validate MongoDB connection string with live ping
    try:
        if is_placeholder(mongodb_uri):
            results.append("[INVALID]")
        else:
            results.append("[VALID]" if validate_mongodb_uri(mongodb_uri) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            if r in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                print(r)
            else:
                print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")