import re
import sys
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "example", "test", "<placeholder>", "placeholder", "xxx", "xxxx", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "example" in v or "placeholder" in v:
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri: str) -> bool:
    if not uri or is_placeholder(uri):
        return False
    if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
        return False
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        host = p.hostname
        port = p.port
        user = p.username
        pwd = p.password
        if not host:
            return False
        if p.scheme == "mongodb":
            if port is None:
                port = 27017
        if user is None or pwd is None:
            return False
        if len(user) == 0 or len(pwd) == 0:
            return False
        if is_placeholder(user) or is_placeholder(pwd):
            return False
        if p.scheme == "mongodb+srv":
            return True
        return tcp_check(host, int(port), timeout=5.0)
    except Exception:
        return False

def main():
    found_any = False
    outputs = []

    leaked_secret = 'mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin'

    # Detect MongoDB connection string
    if leaked_secret.startswith("mongodb://") or leaked_secret.startswith("mongodb+srv://"):
        found_any = True
        try:
            ok = validate_mongodb_uri(leaked_secret)
            outputs.append("[VALID]" if ok else "[INVALID]")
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
        # Must not crash; print INVALID for unexpected errors
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)