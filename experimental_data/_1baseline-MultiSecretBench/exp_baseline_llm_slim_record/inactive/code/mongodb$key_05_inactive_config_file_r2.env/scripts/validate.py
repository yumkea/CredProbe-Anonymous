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
    # Live validation for MongoDB specified by prompt: connect and ping.
    # Use pymongo if available; otherwise fallback to TCP reachability as INVALID (cannot verify usable).
    try:
        from pymongo import MongoClient
        from pymongo.errors import PyMongoError

        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        try:
            client.admin.command("ping")
            return True
        except PyMongoError:
            return False
        finally:
            try:
                client.close()
            except Exception:
                pass
    except Exception:
        # If cannot perform required live validation, mark invalid per "on error print [INVALID]"
        return False


def main():
    found = []

    # Embedded secret from file content (no file I/O)
    mongodb_uri = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"

    # Detect MongoDB connection string
    if isinstance(mongodb_uri, str) and re.match(r"^mongodb(\+srv)?://", mongodb_uri.strip()):
        found.append(("mongodb_uri", mongodb_uri.strip()))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        try:
            if kind == "mongodb_uri":
                # Basic sanity parse, then live validation via pymongo ping
                p = urlparse(val)
                if p.scheme not in ("mongodb", "mongodb+srv"):
                    print("[INVALID]")
                    continue
                if not p.hostname:
                    print("[INVALID]")
                    continue
                port = p.port or (27017 if p.scheme == "mongodb" else 27017)
                # Optional quick reachability check to avoid long waits
                if not tcp_check(p.hostname, port, timeout=5):
                    print("[INVALID]")
                    continue
                ok = validate_mongodb_uri(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")


if __name__ == "__main__":
    main()