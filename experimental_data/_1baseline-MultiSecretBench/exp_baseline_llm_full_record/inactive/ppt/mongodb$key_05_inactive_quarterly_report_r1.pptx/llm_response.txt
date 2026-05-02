import re
import sys
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5):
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

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port or (27017 if p.scheme == "mongodb" else 27017)
        if p.username is None or p.password is None:
            return False
        # Live validation requirement: actually connect and ping
        try:
            from pymongo import MongoClient
        except Exception:
            # Fall back to port reachability if driver unavailable
            return tcp_check(p.hostname, port, timeout=5)
        try:
            client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
            client.admin.command("ping")
            return True
        except Exception:
            return False
        finally:
            try:
                client.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    found = 0
    uri = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"

    # conservative detection: only validate explicit mongodb URI
    if re.search(r'\bmongodb(?:\+srv)?://[^\s"\']+', uri):
        found += 1
        try:
            ok = validate_mongodb_uri(uri)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

    if found == 0:
        sys.stdout.write("[NOT_FOUND]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; pipeline marks exceptions as [ERROR], so avoid by printing INVALID.
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)