import re
import socket
from urllib.parse import urlparse

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri: str) -> str:
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return "[INVALID]"
        if not p.hostname:
            return "[INVALID]"
        port = p.port if p.port is not None else (27017 if p.scheme == "mongodb" else 27017)
        if port <= 0 or port > 65535:
            return "[INVALID]"
        # Live validation: TCP reachability only (safe); no authentication attempt required by spec.
        return "[VALID]" if tcp_check(p.hostname, int(port), timeout=5.0) else "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    # Extracted secret from provided file content (embedded as string literal)
    mongodb_uri = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"

    # Minimal detection: only act if it looks like a MongoDB connection string
    if isinstance(mongodb_uri, str) and re.search(r"\bmongodb(\+srv)?://", mongodb_uri):
        findings.append(("mongodb_uri", mongodb_uri))

    if not findings:
        print("[NOT_FOUND]")
        return

    for _, val in findings:
        print(validate_mongodb_uri(val))

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")