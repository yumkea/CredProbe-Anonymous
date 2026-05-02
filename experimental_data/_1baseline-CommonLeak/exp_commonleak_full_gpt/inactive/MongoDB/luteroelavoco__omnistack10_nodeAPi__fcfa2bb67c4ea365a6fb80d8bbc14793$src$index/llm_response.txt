import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5):
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        try:
            s.close()
        except Exception:
            pass
        return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    try:
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        u = urlparse(uri)
        if not u.hostname:
            return False
        port = u.port or (27017 if uri.startswith("mongodb://") else 27017)
        if not tcp_check(u.hostname, port, timeout=5):
            return False
        try:
            import pymongo
            client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
            client.admin.command("ping")
            try:
                client.close()
            except Exception:
                pass
            return True
        except Exception:
            return False
    except Exception:
        return False

def main():
    found_any = False

    mongodb_uri = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority"
    if mongodb_uri:
        found_any = True
        ok = validate_mongodb_uri(mongodb_uri)
        print("[VALID]" if ok else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")