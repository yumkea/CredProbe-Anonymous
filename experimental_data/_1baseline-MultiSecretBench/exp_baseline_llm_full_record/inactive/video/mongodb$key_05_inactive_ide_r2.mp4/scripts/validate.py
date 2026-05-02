import socket
from urllib.parse import urlparse

try:
    from pymongo import MongoClient
except Exception:
    MongoClient = None


def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def validate_mongodb_uri(uri: str) -> bool:
    if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
        return False

    parsed = urlparse(uri)
    host = parsed.hostname
    port = parsed.port or (27017 if parsed.scheme == "mongodb" else 27017)
    if not host:
        return False

    # Live validation: prefer real MongoDB ping, otherwise TCP connect check.
    if MongoClient is not None:
        try:
            client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
            client.admin.command("ping")
            return True
        except Exception:
            return False

    return tcp_reachable(host, int(port), timeout=5.0)


def main() -> None:
    found = []

    # Extracted secret from provided file content (hardcoded, no file I/O)
    mongodb_uri = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"
    found.append(("mongodb_uri", mongodb_uri))

    if not found:
        print("[NOT_FOUND]")
        return

    for _, value in found:
        try:
            ok = validate_mongodb_uri(value)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")


if __name__ == "__main__":
    main()