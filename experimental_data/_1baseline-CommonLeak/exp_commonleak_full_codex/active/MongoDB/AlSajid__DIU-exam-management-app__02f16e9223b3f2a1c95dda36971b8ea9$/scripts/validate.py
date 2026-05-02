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
        "example", "test", "dummy", "sample", "null", "none"
    }
    if s in placeholders:
        return True
    if "your_" in s or "replace_" in s:
        return True
    return False

def validate_gemini_key(k: str) -> bool:
    return bool(re.fullmatch(r"AIza[0-9A-Za-z\-_]{35}", k))

def validate_mongodb(uri: str) -> bool:
    try:
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False

def main():
    results = []

    content = """NEXT_PUBLIC_APIKEY=AIzaSyCVl3TJ0afZnkpsGAMRctfEzn9jMaTHup8
NEXT_PUBLIC_AUTHDOMAIN=diu-ems.firebaseapp.com
NEXT_PUBLIC_PROJECTID=diu-ems
NEXT_PUBLIC_storageBucket=diu-ems.appspot.com
NEXT_PUBLIC_MESSAGINGSENDERID=354968863253
NEXT_PUBLIC_APPID=1:354968863253:web:fdd9777a25da141f74441c
NEXT_PUBLIC_MEASUREMENTID=G-YBYVCTTTQG
MONGODB_URI="known_key": "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin
"""

    # Gemini/Google AI key
    m = re.search(r'NEXT_PUBLIC_APIKEY=([^\s"\']+)', content)
    if m:
        key = m.group(1).strip()
        if is_placeholder(key):
            results.append("[INVALID]")
        else:
            results.append("[VALID]" if validate_gemini_key(key) else "[INVALID]")

    # MongoDB URI (even if malformed line, extract mongodb://...)
    mdb_matches = re.findall(r'(mongodb(?:\+srv)?://[^\s"\']+)', content)
    for uri in mdb_matches:
        if is_placeholder(uri):
            results.append("[INVALID]")
        else:
            ok = validate_mongodb(uri)
            results.append("[VALID]" if ok else "[INVALID]")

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