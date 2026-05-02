import re
import json
import base64
from urllib.parse import urlparse
import requests
import pymongo

def is_placeholder(v: str) -> bool:
    p = {"xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test", "dummy", "sample"}
    s = v.strip().lower()
    return s in p or "your_" in s or "placeholder" in s

def validate_gemini_key(key: str) -> bool:
    if is_placeholder(key):
        return False
    return re.fullmatch(r"AIza[0-9A-Za-z_\-]{35}", key) is not None

def validate_mongodb_uri(uri: str) -> bool:
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not parsed.hostname:
            return False
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def detect_items():
    content = """NEXT_PUBLIC_APIKEY=AIzaSyCVl3TJ0afZnkpsGAMRctfEzn9jMaTHup8
NEXT_PUBLIC_AUTHDOMAIN=diu-ems.firebaseapp.com
NEXT_PUBLIC_PROJECTID=diu-ems
NEXT_PUBLIC_storageBucket=diu-ems.appspot.com
NEXT_PUBLIC_MESSAGINGSENDERID=354968863253
NEXT_PUBLIC_APPID=1:354968863253:web:fdd9777a25da141f74441c
NEXT_PUBLIC_MEASUREMENTID=G-YBYVCTTTQG
MONGODB_URI=mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"""
    items = []
    m = re.search(r"NEXT_PUBLIC_APIKEY=(AIza[0-9A-Za-z_\-]{35})", content)
    if m:
        items.append(("gemini", m.group(1)))
    m2 = re.search(r"MONGODB_URI=(mongodb(?:\+srv)?://[^\s]+)", content)
    if m2:
        items.append(("mongodb", m2.group(1)))
    return items

if __name__ == "__main__":
    try:
        found = detect_items()
        if not found:
            print("[NOT_FOUND]")
        else:
            for kind, value in found:
                try:
                    if kind == "gemini":
                        print("[VALID]" if validate_gemini_key(value) else "[INVALID]")
                    elif kind == "mongodb":
                        print("[VALID]" if validate_mongodb_uri(value) else "[INVALID]")
                    else:
                        print("[INVALID]")
                except Exception:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")