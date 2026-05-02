import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False

        host = u.hostname
        port = u.port or (27017 if u.scheme == "mongodb" else 27017)
        user = u.username
        pwd = u.password

        if not host or not user or pwd is None:
            return False

        # Basic sanity on credentials (non-placeholder, reasonable length)
        user_dec = unquote(user)
        pwd_dec = unquote(pwd)
        if len(user_dec) < 1 or len(pwd_dec) < 8:
            return False
        if re.search(r"(?i)\b(changeme|change_me|your|example|test(?!user)|todo|xxx|placeholder)\b", pwd_dec):
            return False

        # Live validation allowed method: TCP reachability check only
        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def main():
    found_any = False
    outputs = []

    # Extracted from provided file content
    mongodb_uri = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority"

    # Detect MongoDB connection string
    if mongodb_uri and mongodb_uri.startswith(("mongodb://", "mongodb+srv://")):
        found_any = True
        try:
            outputs.append("[VALID]" if validate_mongodb_uri(mongodb_uri) else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for unhandled exceptions
        print("[INVALID]")