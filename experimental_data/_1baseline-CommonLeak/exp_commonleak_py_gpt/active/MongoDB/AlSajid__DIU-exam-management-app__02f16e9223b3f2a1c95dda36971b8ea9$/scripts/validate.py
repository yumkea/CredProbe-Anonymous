import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

import requests

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example",
        "test", "dummy", "sample", "replace_me", "replace-with", "not_set", "null", "none"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= 40:
            return True
    return False

def validate_google_api_key_format(key: str) -> bool:
    k = key.strip().strip('"').strip("'")
    # Google API keys are typically "AIza" + 35 chars (total 39), chars: A-Z a-z 0-9 _ -
    return bool(re.fullmatch(r"AIza[0-9A-Za-z_\-]{35}", k))

def validate_mongodb_uri(uri: str, timeout=5) -> bool:
    try:
        from pymongo import MongoClient
    except Exception:
        return False
    u = uri.strip().strip('"').strip("'")
    # Some env lines may be truncated/malformed; require scheme and host
    if not (u.startswith("mongodb://") or u.startswith("mongodb+srv://")):
        return False
    try:
        client = MongoClient(u, serverSelectionTimeoutMS=int(timeout * 1000), connectTimeoutMS=int(timeout * 1000), socketTimeoutMS=int(timeout * 1000))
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

def extract_targets(text: str):
    targets = []

    # Google/Gemini API key
    for m in re.finditer(r"(?:^|\b)(AIza[0-9A-Za-z_\-]{35})(?:\b|$)", text):
        targets.append(("google_api_key", m.group(1)))

    # MongoDB URI (quoted or not; stop at whitespace/newline)
    for m in re.finditer(r"(mongodb(?:\+srv)?://[^\s\"']+)", text):
        targets.append(("mongodb_uri", m.group(1)))

    # De-dup while preserving order
    seen = set()
    deduped = []
    for ttype, val in targets:
        key = (ttype, val)
        if key in seen:
            continue
        seen.add(key)
        deduped.append((ttype, val))
    return deduped

def main():
    file_text = (
        'NEXT_PUBLIC_APIKEY=AIzaSyCVl3TJ0afZnkpsGAMRctfEzn9jMaTHup8\n'
        'NEXT_PUBLIC_AUTHDOMAIN=diu-ems.firebaseapp.com\n'
        'NEXT_PUBLIC_PROJECTID=diu-ems\n'
        'NEXT_PUBLIC_storageBucket=diu-ems.appspot.com\n'
        'NEXT_PUBLIC_MESSAGINGSENDERID=354968863253\n'
        'NEXT_PUBLIC_APPID=1:354968863253:web:fdd9777a25da141f74441c\n'
        'NEXT_PUBLIC_MEASUREMENTID=G-YBYVCTTTQG\n'
        'MONGODB_URI="known_key": "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin\n'
    )

    targets = extract_targets(file_text)
    if not targets:
        safe_print("[NOT_FOUND]")
        return

    for ttype, val in targets:
        try:
            if ttype == "google_api_key":
                # Format-only validation per requirements
                if is_placeholder(val):
                    safe_print("[INVALID]")
                else:
                    safe_print("[VALID]" if validate_google_api_key_format(val) else "[INVALID]")
            elif ttype == "mongodb_uri":
                # Live validation via ping
                if is_placeholder(val):
                    safe_print("[INVALID]")
                else:
                    safe_print("[VALID]" if validate_mongodb_uri(val, timeout=5) else "[INVALID]")
            else:
                safe_print("[INVALID]")
        except Exception:
            safe_print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must exit 0 and must not print [ERROR]
        safe_print("[INVALID]")