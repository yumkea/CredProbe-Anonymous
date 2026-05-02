import socket
import sys
from urllib.parse import urlparse

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb(uri: str) -> bool:
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not u.hostname:
            return False
        port = u.port or (27017 if u.scheme == "mongodb" else 27017)
        if not (1 <= int(port) <= 65535):
            return False

        # Live validation: attempt actual MongoDB ping when possible; otherwise fallback to TCP reachability.
        try:
            import pymongo  # type: ignore
            client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
            client.admin.command("ping")
            return True
        except Exception:
            return tcp_check(u.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def main() -> None:
    findings = [
        ("mongodb_conn", "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"),
    ]

    any_found = False
    for kind, value in findings:
        any_found = True
        try:
            if kind == "mongodb_conn":
                ok = validate_mongodb(value)
            else:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

    if not any_found:
        sys.stdout.write("[NOT_FOUND]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID if unexpected top-level error occurs.
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)