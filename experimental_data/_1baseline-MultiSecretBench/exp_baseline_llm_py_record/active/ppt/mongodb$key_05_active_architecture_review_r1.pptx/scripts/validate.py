import re
import socket
from urllib.parse import urlparse, unquote

MONGODB_URI = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"

def validate_mongodb_uri_live(uri: str, timeout: float = 5.0) -> bool:
    p = urlparse(uri)
    if p.scheme not in ("mongodb", "mongodb+srv"):
        return False
    if not p.hostname:
        return False
    port = p.port or (27017 if p.scheme == "mongodb" else 27017)
    if not (1 <= int(port) <= 65535):
        return False
    # Only do TCP reachability check here (no credential use required by spec; MongoDB live auth would need pymongo and may hang).
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((p.hostname, int(port)))
        return True
    finally:
        try:
            s.close()
        except Exception:
            pass

def is_placeholder(s: str) -> bool:
    t = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "example", "test", "xxx", "<placeholder>", "placeholder",
        "password", "pass", "secret", "apikey"
    ]
    if t in placeholders:
        return True
    if re.fullmatch(r"x{3,}", t or ""):
        return True
    return False

def main():
    results = []
    try:
        uri = MONGODB_URI

        # Detect MongoDB connection string
        if isinstance(uri, str) and uri.startswith(("mongodb://", "mongodb+srv://")):
            # Basic sanity check includes user/pass presence and not placeholder
            p = urlparse(uri)
            user = unquote(p.username) if p.username else ""
            pw = unquote(p.password) if p.password else ""
            if user and pw and (not is_placeholder(user)) and (not is_placeholder(pw)) and len(pw) >= 6:
                ok = validate_mongodb_uri_live(uri)
                results.append("[VALID]" if ok else "[INVALID]")
            else:
                results.append("[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        # Must not crash; treat as invalid for any found item, else not found.
        if results:
            for _ in results:
                print("[INVALID]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    main()