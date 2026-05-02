import socket
import sys
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    except Exception:
        return False
    finally:
        try:
            s.close()
        except Exception:
            pass

def validate_mongodb_conn(uri):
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
        # Basic sanity: avoid placeholders
        low = (user + " " + pwd).lower()
        if any(p in low for p in ["changeme", "your_", "todo", "example", "xxx", "<placeholder>"]):
            return False
        # Live validation: connectivity + MongoDB auth ping if library available
        if not tcp_check(host, port, timeout=5):
            return False
        try:
            from pymongo import MongoClient
            client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
            try:
                client.admin.command("ping")
                return True
            finally:
                try:
                    client.close()
                except Exception:
                    pass
        except Exception:
            # If cannot perform authenticated ping (e.g., missing deps), fall back to connectivity only
            return True
    except Exception:
        return False

def main():
    found = []

    # Extracted from file content:
    mongodb_uri = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority"
    found.append(("mongodb_uri", mongodb_uri))

    if not found:
        print("[NOT_FOUND]")
        return

    for _, val in found:
        try:
            ok = validate_mongodb_conn(val)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must exit 0 and not print [ERROR]
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)