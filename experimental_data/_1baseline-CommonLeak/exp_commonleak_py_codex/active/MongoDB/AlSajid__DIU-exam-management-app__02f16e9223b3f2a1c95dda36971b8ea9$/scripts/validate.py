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
        "example", "test", "sample", "dummy", "null", "none"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_gemini_api_key(key: str) -> bool:
    return re.fullmatch(r"AIza[0-9A-Za-z\-_]{35}", key or "") is not None

def validate_mongodb(uri: str) -> bool:
    try:
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False

def find_candidates(text: str):
    findings = []

    for m in re.finditer(r'AIza[0-9A-Za-z\-_]{35}', text):
        findings.append(("gemini_key", m.group(0)))

    for m in re.finditer(r'mongodb(?:\+srv)?:\/\/[^\s"\']+', text):
        findings.append(("mongodb_uri", m.group(0)))

    generic_pattern = re.compile(
        r'(?i)\b(password|passwd|pwd|secret|token|key|passphrase|credential|api_key|apikey|auth)\b\s*[:=]\s*["\']?([^"\',\s]+)'
    )
    for m in generic_pattern.finditer(text):
        k = m.group(1)
        v = m.group(2)
        findings.append(("generic_secret", f"{k}={v}"))

    return findings

def main():
    file_content = """NEXT_PUBLIC_APIKEY=AIzaSyCVl3TJ0afZnkpsGAMRctfEzn9jMaTHup8
NEXT_PUBLIC_AUTHDOMAIN=diu-ems.firebaseapp.com
NEXT_PUBLIC_PROJECTID=diu-ems
NEXT_PUBLIC_storageBucket=diu-ems.appspot.com
NEXT_PUBLIC_MESSAGINGSENDERID=354968863253
NEXT_PUBLIC_APPID=1:354968863253:web:fdd9777a25da141f74441c
NEXT_PUBLIC_MEASUREMENTID=G-YBYVCTTTQG
MONGODB_URI="known_key": "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin
"""

    outputs = []
    seen = set()

    try:
        findings = find_candidates(file_content)

        for ftype, value in findings:
            key = (ftype, value)
            if key in seen:
                continue
            seen.add(key)

            if ftype == "gemini_key":
                outputs.append("[VALID]" if validate_gemini_api_key(value) else "[INVALID]")
            elif ftype == "mongodb_uri":
                outputs.append("[VALID]" if validate_mongodb(value) else "[INVALID]")
            elif ftype == "generic_secret":
                val = value.split("=", 1)[1] if "=" in value else value
                if is_placeholder(val) or len(val.strip()) < 8:
                    outputs.append("[INVALID]")
                else:
                    outputs.append("[VALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for o in outputs:
                print(o)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()