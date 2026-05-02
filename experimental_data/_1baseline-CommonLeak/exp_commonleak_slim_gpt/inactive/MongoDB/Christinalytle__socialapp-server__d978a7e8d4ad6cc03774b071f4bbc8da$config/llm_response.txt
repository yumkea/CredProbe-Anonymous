import re
import socket
from urllib.parse import urlparse

FILE_TEXT = """module.exports = {
    MONGODB: 'mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority',
    SECRET_KEY: 'some very secret key'
}
"""

def safe_print(label):
    if label in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        print(label)

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "tbd", "xxx", "example", "<placeholder>", "placeholder", "test", "sample",
        "dummy", "secret", "password"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_mongodb_uri(uri: str) -> str:
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return "[INVALID]"
        host = u.hostname
        port = u.port or (27017 if u.scheme == "mongodb" else 27017)
        if not host:
            return "[INVALID]"
        # TCP reachability check (no auth attempt required by spec)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5.0)
        try:
            s.connect((host, int(port)))
        finally:
            try:
                s.close()
            except Exception:
                pass
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def validate_generic_secret(val: str) -> str:
    try:
        v = val.strip()
        if not v or len(v) < 8:
            return "[INVALID]"
        if is_placeholder(v):
            return "[INVALID]"
        # If it looks like a phrase, still treat as non-placeholder secret per rules
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def extract_js_string_value(key: str, text: str):
    # Matches KEY: '...'
    m = re.search(r"\b" + re.escape(key) + r"\s*:\s*'([^']*)'", text)
    return m.group(1) if m else None

def main():
    results = []

    mongo = extract_js_string_value("MONGODB", FILE_TEXT)
    if mongo:
        results.append(validate_mongodb_uri(mongo))

    secret = extract_js_string_value("SECRET_KEY", FILE_TEXT)
    if secret:
        results.append(validate_generic_secret(secret))

    if not results:
        safe_print("[NOT_FOUND]")
        return

    for r in results:
        safe_print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; on unexpected error mark as invalid for one detected item, else NOT_FOUND
        safe_print("[INVALID]")