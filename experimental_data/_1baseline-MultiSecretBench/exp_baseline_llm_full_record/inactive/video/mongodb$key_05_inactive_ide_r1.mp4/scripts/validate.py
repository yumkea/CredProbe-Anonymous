import socket
from urllib.parse import urlparse
import pymongo

MONGODB_URI = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"

def validate_mongodb(uri: str, timeout: float = 5.0) -> bool:
    p = urlparse(uri)
    if p.scheme not in ("mongodb", "mongodb+srv"):
        return False
    if not p.hostname:
        return False
    port = p.port if p.port else (27017 if p.scheme == "mongodb" else 27017)

    # Fast reachability check first
    try:
        s = socket.create_connection((p.hostname, port), timeout=timeout)
        s.close()
    except Exception:
        return False

    try:
        client = pymongo.MongoClient(
            uri,
            serverSelectionTimeoutMS=int(timeout * 1000),
            connectTimeoutMS=int(timeout * 1000),
            socketTimeoutMS=int(timeout * 1000),
            retryWrites=False,
        )
        client.admin.command("ping")
        return True
    except Exception:
        return False

def main() -> None:
    try:
        ok = validate_mongodb(MONGODB_URI)
        print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()