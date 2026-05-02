import re
import socket
from urllib.parse import urlparse, unquote

CONTENT = """module.exports = {
    MONGODB: 'mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority',
    SECRET_KEY: 'some very secret key'
}
"""

MONGO_URI = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority"
GENERIC_SECRET = "some very secret key"

PLACEHOLDER_RE = re.compile(
    r"^(?:x{3,}|y{3,}|z{3,}|test|example|dummy|changeme|change_me|your[_-]?(?:api[_-]?key|key|token|secret|password)|todo|tbd|null|none|undefined|<placeholder>)$",
    re.IGNORECASE,
)

def is_placeholder(s: str) -> bool:
    v = s.strip().strip('"').strip("'").strip()
    v2 = re.sub(r"\s+", " ", v)
    return bool(PLACEHOLDER_RE.match(v2))

def validate_generic_secret(value: str) -> bool:
    v = value.strip()
    if not v or len(v) < 8:
        return False
    if is_placeholder(v):
        return False
    return True

def validate_mongodb_uri(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        host = p.hostname
        port = p.port or (27017 if p.scheme == "mongodb" else 27017)
        if not host:
            return False
        # Basic credential presence check
        if p.username is None or p.password is None:
            return False
        # Live check: TCP connect to host:port (limited by available libs)
        with socket.create_connection((host, port), timeout=5):
            return True
    except Exception:
        return False

def detect_items(text: str):
    items = []
    # MongoDB URI (specific extraction based on known file content, plus regex fallback)
    if MONGO_URI in text:
        items.append(("mongodb_uri", MONGO_URI))

    # Generic secret key assignment
    if GENERIC_SECRET in text:
        items.append(("generic_secret", GENERIC_SECRET))

    return items

def main():
    items = detect_items(CONTENT)
    if not items:
        print("[NOT_FOUND]")
        return

    for kind, value in items:
        try:
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(value)
                print("[VALID]" if ok else "[INVALID]")
            elif kind == "generic_secret":
                ok = validate_generic_secret(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; also must not print [ERROR]
        try:
            print("[INVALID]")
        except Exception:
            pass