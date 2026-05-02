import re
import base64
import json
import socket
from urllib.parse import urlparse

CONTENT = r'''module.exports = {
  mongoURI: "", // Insert your MongoDB connection URI here
  /* Example DB connection 
    "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
    
    */
  secretOrKey: "" // Add your secret string or key here
};
'''

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'").strip()
    if v == "":
        return True
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your api key here", "your_api_key_here",
        "yourtokenhere", "your_token_here", "todo", "tbd", "placeholder", "<placeholder>",
        "example", "test", "dummy", "xxxx", "xxx", "insert your", "add your"
    ]
    if any(p in low for p in placeholders):
        return True
    return False

def validate_mongodb_uri(uri: str) -> bool:
    try:
        from pymongo import MongoClient
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def extract_mongodb_uris(text: str):
    # Prefer explicit mongodb://... patterns inside quotes/comments
    uris = []
    for m in re.finditer(r'(mongodb(?:\+srv)?://[^\s"\'`<>]+)', text):
        uris.append(m.group(1))
    # Deduplicate preserving order
    seen = set()
    out = []
    for u in uris:
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out

def main():
    results = []

    # 1) MongoDB connection strings
    for uri in extract_mongodb_uris(CONTENT):
        # If it looks like an example, treat as placeholder
        if is_placeholder(uri):
            results.append(False)
            continue
        # Live validate via pymongo ping
        results.append(validate_mongodb_uri(uri))

    # 2) Generic secrets: secretOrKey and mongoURI keys with values
    # Extract simple JS key/value pairs like: key: "value"
    for m in re.finditer(r'\b(mongoURI|secretOrKey)\b\s*:\s*("([^"]*)"|\'([^\']*)\')', CONTENT):
        key = m.group(1)
        val = m.group(3) if m.group(3) is not None else m.group(4)
        if val is None:
            continue
        if is_placeholder(val) or len(val.strip()) < 8:
            # empty/placeholder/too short
            results.append(False)
        else:
            results.append(True)

    if not results:
        print("[NOT_FOUND]")
        return

    for ok in results:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; classify as invalid if something goes wrong
        print("[INVALID]")