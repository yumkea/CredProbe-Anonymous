import re
import socket
from urllib.parse import urlparse, unquote

def safe_tcp_connect(host, port, timeout=5):
    try:
        if not host or not port:
            return False
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        host = u.hostname
        port = u.port if u.port is not None else (27017 if u.scheme == "mongodb" else 27017)
        user = u.username
        pwd = u.password
        if not host or user is None or pwd is None:
            return False
        if len(unquote(user)) == 0 or len(unquote(pwd)) == 0:
            return False
        return safe_tcp_connect(host, port, timeout=5)
    except Exception:
        return False

def main():
    found_any = False

    mongodb_uri = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"

    # Detect MongoDB connection string
    if re.search(r"\bmongodb(\+srv)?://", mongodb_uri):
        found_any = True
        try:
            ok = validate_mongodb_uri(mongodb_uri)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; on unexpected error, degrade to INVALID if something was expected, else NOT_FOUND
        print("[INVALID]")