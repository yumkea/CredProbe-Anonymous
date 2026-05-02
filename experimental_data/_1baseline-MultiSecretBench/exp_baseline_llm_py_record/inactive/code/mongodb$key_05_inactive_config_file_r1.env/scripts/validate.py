import re
import socket
from urllib.parse import urlparse, unquote

FILE_CONTENT = """APP_NAME=shadowforge
SECRET_TYPE="MongoDB Connection String"
SECRET_STATUS="inactive"
LEAKED_SECRET="mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""

def extract_mongodb_uris(text):
    uris = []
    for m in re.finditer(r'mongodb(?:\+srv)?://[^\s"\'<>]+', text):
        uris.append(m.group(0))
    return list(dict.fromkeys(uris))

def tcp_connectable(host, port, timeout=5):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    finally:
        try:
            s.close()
        except Exception:
            pass

def validate_mongodb_uri(uri):
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        host = u.hostname
        port = u.port or (27017 if u.scheme == "mongodb" else 27017)
        if not host:
            return False
        _ = unquote(u.username) if u.username is not None else None
        _ = unquote(u.password) if u.password is not None else None
        if u.username is None or u.password is None:
            return False
        if len(u.username) == 0 or len(u.password) == 0:
            return False
        return tcp_connectable(host, port, timeout=5)
    except Exception:
        return False

def main():
    try:
        items = []
        mongodb_uris = extract_mongodb_uris(FILE_CONTENT)
        for uri in mongodb_uris:
            items.append(("mongodb_uri", uri))

        if not items:
            print("[NOT_FOUND]")
            return

        for kind, value in items:
            ok = False
            try:
                if kind == "mongodb_uri":
                    ok = validate_mongodb_uri(value)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()