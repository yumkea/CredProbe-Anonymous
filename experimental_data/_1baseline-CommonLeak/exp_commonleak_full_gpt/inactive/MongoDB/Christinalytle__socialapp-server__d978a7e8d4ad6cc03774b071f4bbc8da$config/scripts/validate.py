import re
import socket
from urllib.parse import urlparse, unquote

FILE_TEXT = """module.exports = {
    MONGODB: 'mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority',
    SECRET_KEY: 'some very secret key'
}
"""

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "<placeholder>", "placeholder", "example", "sample", "dummy", "xxx"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x+", v):
        return True
    if "example" in v or "placeholder" in v:
        return True
    return False

def validate_mongodb_uri(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        host = p.hostname
        port = p.port or (27017 if p.scheme == "mongodb" else 27017)
        if not host:
            return False
        if p.username is None or p.password is None:
            return False
        # TCP reachability check to MongoDB port (no auth attempt required by spec for MongoDB)
        s = socket.create_connection((host, port), timeout=5)
        try:
            return True
        finally:
            try:
                s.close()
            except Exception:
                pass
    except Exception:
        return False

def validate_generic_secret(val: str) -> bool:
    try:
        if not val or not val.strip():
            return False
        if is_placeholder(val):
            return False
        # Heuristic: must be reasonably long and not purely common words
        if len(val.strip()) < 8:
            return False
        # Disallow obvious non-secret phrases
        if re.search(r"\b(secret|key|token|password)\b", val.strip().lower()) and len(val.strip()) < 12:
            return False
        return True
    except Exception:
        return False

def extract_js_single_quoted_value(key: str, text: str):
    m = re.search(r"\b" + re.escape(key) + r"\s*:\s*'([^']*)'", text)
    return m.group(1) if m else None

def main():
    results = []

    try:
        mongo_uri = extract_js_single_quoted_value("MONGODB", FILE_TEXT)
        if mongo_uri:
            ok = validate_mongodb_uri(mongo_uri)
            results.append("[VALID]" if ok else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    try:
        secret_key = extract_js_single_quoted_value("SECRET_KEY", FILE_TEXT)
        if secret_key:
            ok = validate_generic_secret(secret_key)
            results.append("[VALID]" if ok else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
        return

    for r in results:
        print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid finding if something unexpected happens.
        # If nothing was printed yet, print a single INVALID line.
        try:
            print("[INVALID]")
        except Exception:
            pass