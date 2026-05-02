import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port
        if p.scheme == "mongodb+srv":
            port = 27017
        if port is None:
            port = 27017
        if port <= 0 or port > 65535:
            return False
        # Prefer live validation via pymongo if available; fallback to TCP connectivity.
        try:
            import pymongo  # type: ignore
            client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000, tlsAllowInvalidCertificates=False)
            client.admin.command("ping")
            return True
        except Exception:
            return tcp_check(p.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def main() -> None:
    results = []
    secrets = [
        "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin",
    ]

    if not secrets:
        print("[NOT_FOUND]")
        return

    for s in secrets:
        try:
            ok = validate_mongodb(s)
            results.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; emit INVALID per detected item is not possible here, so emit one INVALID.
        print("[INVALID]")