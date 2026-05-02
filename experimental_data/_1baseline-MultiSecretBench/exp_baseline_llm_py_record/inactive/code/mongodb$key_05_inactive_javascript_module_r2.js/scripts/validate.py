import re
import sys
import socket
from urllib.parse import urlparse, unquote

try:
    import pymongo
except Exception:
    pymongo = None

LEAKED = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "todo", "tbd", "xxx", "example", "sample", "<placeholder>", "placeholder",
        "test", "dummy", "replace_me"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "password" in v or "secret" in v):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri: str) -> bool:
    try:
        if not isinstance(uri, str) or not uri:
            return False
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False

        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False

        if not u.hostname:
            return False

        port = u.port
        if u.scheme == "mongodb":
            if port is None:
                port = 27017
        else:
            # For SRV we can't do SRV resolution without dns libs; do basic format checks
            port = 27017

        user = u.username
        pwd = u.password
        if user is not None and pwd is not None:
            user = unquote(user)
            pwd = unquote(pwd)
            if is_placeholder(user) or is_placeholder(pwd) or len(pwd) < 4:
                return False

        # Attempt live validation: MongoDB ping if driver available; else TCP reachability.
        if pymongo is not None:
            try:
                client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
                client.admin.command("ping")
                return True
            except Exception:
                return False
        else:
            return tcp_reachable(u.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def main():
    results = []

    # Detect MongoDB connection string(s)
    candidates = []
    if re.search(r"^mongodb(\+srv)?:\/\/", LEAKED.strip()):
        candidates.append(LEAKED.strip())

    for c in candidates:
        ok = validate_mongodb_uri(c)
        results.append("[VALID]" if ok else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID if something unexpected happens
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)