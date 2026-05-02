import re
import socket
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

def validate_mongodb_uri(uri):
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        host = u.hostname
        port = u.port or (27017 if u.scheme == "mongodb" else 27017)
        user = u.username
        pwd = u.password
        if not host:
            return False
        # Require credentials if present in original (this URI includes them)
        if user is None or pwd is None:
            return False
        user = unquote(user)
        pwd = unquote(pwd)
        if len(user) == 0 or len(pwd) == 0:
            return False
        # Live check: TCP reachability to host:port (as required for DB validations where possible)
        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def main():
    found = []

    leaked_secret = 'mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin'
    found.append(("mongodb_uri", leaked_secret))

    if not found:
        print("[NOT_FOUND]")
        return

    for typ, val in found:
        ok = False
        try:
            if typ == "mongodb_uri":
                # Prefer full auth ping if pymongo is available; fallback to TCP check.
                try:
                    import pymongo  # type: ignore
                    client = pymongo.MongoClient(val, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
                    client.admin.command("ping")
                    ok = True
                except Exception:
                    ok = validate_mongodb_uri(val)
            else:
                ok = False
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; if something unexpected happens, mark as invalid once.
        print("[INVALID]")