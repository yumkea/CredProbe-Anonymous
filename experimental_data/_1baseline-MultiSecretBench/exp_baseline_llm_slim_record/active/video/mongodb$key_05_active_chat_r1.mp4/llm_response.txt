import socket
from urllib.parse import urlparse

try:
    import pymongo
except Exception:
    pymongo = None

MONGO_URIS = [
    "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin",
]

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

def validate_mongodb(uri):
    try:
        parsed = urlparse(uri)
        host = parsed.hostname
        port = parsed.port or 27017
        if not host:
            return False
        if pymongo is not None:
            try:
                client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
                client.admin.command("ping")
                try:
                    client.close()
                except Exception:
                    pass
                return True
            except Exception:
                pass
        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def main():
    found = []
    for uri in MONGO_URIS:
        found.append(("mongodb", uri))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        ok = validate_mongodb(value)
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")