import re
import socket
from urllib.parse import urlparse

LEAKED_SECRET = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"

def validate_mongodb_uri(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port or (27017 if p.scheme == "mongodb" else 27017)
        if not (1 <= int(port) <= 65535):
            return False
        # Require credentials in this case (since URI contains them)
        if p.username is None or p.password is None or p.username == "" or p.password == "":
            return False
        return True
    except Exception:
        return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def main() -> None:
    findings = []

    # Detect MongoDB connection string
    if re.search(r"\bmongodb(\+srv)?://", LEAKED_SECRET):
        findings.append(("mongodb_uri", LEAKED_SECRET))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "mongodb_uri":
                if not validate_mongodb_uri(value):
                    print("[INVALID]")
                    continue
                p = urlparse(value)
                host = p.hostname
                port = p.port or 27017
                # Per instructions: for MongoDB, actually connect and ping.
                # If pymongo unavailable or ping fails, treat as INVALID.
                try:
                    import pymongo  # type: ignore
                    client = pymongo.MongoClient(value, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
                    client.admin.command("ping")
                    print("[VALID]")
                except Exception:
                    # Fallback: if TCP not reachable, definitely invalid; if reachable but auth/handshake fails, still invalid.
                    try:
                        if host and tcp_reachable(host, int(port), timeout=5.0):
                            print("[INVALID]")
                        else:
                            print("[INVALID]")
                    except Exception:
                        print("[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")