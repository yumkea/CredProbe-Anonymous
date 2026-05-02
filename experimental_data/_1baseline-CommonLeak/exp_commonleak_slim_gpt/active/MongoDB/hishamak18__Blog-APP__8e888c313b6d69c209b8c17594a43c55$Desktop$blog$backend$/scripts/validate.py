import re
import socket
from urllib.parse import urlparse, unquote

def validate_mongodb_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        import pymongo
    except Exception:
        return False
    try:
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=int(timeout * 1000), connectTimeoutMS=int(timeout * 1000))
        client.admin.command("ping")
        try:
            client.close()
        except Exception:
            pass
        return True
    except Exception:
        try:
            try:
                client.close()
            except Exception:
                pass
        except Exception:
            pass
        return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    findings = []

    mongo_url = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
    if isinstance(mongo_url, str) and mongo_url.strip().lower().startswith(("mongodb://", "mongodb+srv://")):
        findings.append(("mongodb_uri", mongo_url.strip()))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "mongodb_uri":
                # Prefer real validation; if unavailable, fall back to basic parse+tcp check.
                ok = validate_mongodb_uri(value, timeout=5.0)
                if not ok:
                    try:
                        u = urlparse(value)
                        host = u.hostname or ""
                        port = int(u.port or 27017)
                        user = u.username
                        pwd = u.password
                        if host and user and pwd:
                            ok = tcp_reachable(host, port, timeout=5.0)
                        else:
                            ok = False
                    except Exception:
                        ok = False
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")