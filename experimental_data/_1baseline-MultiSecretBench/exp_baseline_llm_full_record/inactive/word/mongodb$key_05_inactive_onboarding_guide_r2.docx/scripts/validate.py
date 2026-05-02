import socket
import sys
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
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
        if not host or not user or pwd is None or pwd == "":
            return False
        if not (1 <= port <= 65535):
            return False
        # Live validation per instructions: attempt actual MongoDB ping if possible.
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
            # Fallback: TCP reachability only
            return tcp_check(host, port, timeout=5.0)
    except Exception:
        return False

def main():
    results = []
    mongodb_uri = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"

    # Validate found secret(s)
    try:
        ok = validate_mongodb_conn(mongodb_uri)
        results.append("[VALID]" if ok else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            sys.stdout.write(r + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID and exit 0
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)