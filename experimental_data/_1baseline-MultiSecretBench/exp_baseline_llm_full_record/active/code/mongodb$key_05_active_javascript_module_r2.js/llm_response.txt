import re
import socket
from urllib.parse import urlparse, unquote

LEAKED = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"

def tcp_check(host, port, timeout=5.0):
    s = None
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        return True
    except Exception:
        return False
    finally:
        try:
            if s:
                s.close()
        except Exception:
            pass

def validate_mongodb_uri(uri: str) -> bool:
    try:
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (27017 if p.scheme == "mongodb" else 27017)
        # Require explicit creds present here (as in leaked secret)
        if p.username is None or p.password is None:
            return False
        user = unquote(p.username)
        pwd = unquote(p.password)
        if len(user) == 0 or len(pwd) == 0:
            return False

        # Live validation: prefer real MongoDB auth via pymongo if available, else TCP reachability
        try:
            from pymongo import MongoClient
            from pymongo.errors import OperationFailure, ServerSelectionTimeoutError, ConfigurationError
            try:
                client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
                client.admin.command("ping")
                return True
            except (OperationFailure, ConfigurationError):
                return False
            except ServerSelectionTimeoutError:
                return False
            except Exception:
                # Fall back to TCP check if pymongo throws unexpected errors
                return tcp_check(p.hostname, port, timeout=5.0)
        except Exception:
            return tcp_check(p.hostname, port, timeout=5.0)
    except Exception:
        return False

def main():
    found = []

    # Detect MongoDB connection string(s)
    if re.search(r'\bmongodb(\+srv)?:\/\/[^\s"\'<>]+', LEAKED):
        found.append(("mongodb_uri", LEAKED))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        try:
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; do not print [ERROR]
        print("[INVALID]")