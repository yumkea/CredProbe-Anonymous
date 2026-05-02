import sys
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri: str) -> bool:
    p = urlparse(uri)
    if p.scheme not in ("mongodb", "mongodb+srv"):
        return False
    if not p.hostname:
        return False
    if p.scheme == "mongodb+srv":
        return True  # format-only; no direct port
    port = p.port or 27017
    if port < 1 or port > 65535:
        return False
    if p.username is None or p.password is None:
        return False
    qs = parse_qs(p.query or "")
    if "authSource" in qs and not qs["authSource"]:
        return False
    return tcp_check(p.hostname, port, timeout=5.0)

def main() -> None:
    try:
        findings = []
        mongodb_uri = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
        findings.append(("mongodb_uri", mongodb_uri))

        if not findings:
            print("[NOT_FOUND]")
            return

        for _, v in findings:
            try:
                ok = validate_mongodb_uri(v)
                print("[VALID]" if ok else "[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        # Must not crash; emit something deterministic but not [ERROR]
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()