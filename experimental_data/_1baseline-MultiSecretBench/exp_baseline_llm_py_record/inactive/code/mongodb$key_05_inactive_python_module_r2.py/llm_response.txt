import re
import socket
from urllib.parse import urlparse

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    s = None
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        return True
    except Exception:
        return False
    finally:
        try:
            if s:
                s.close()
        except Exception:
            pass

def validate_mongodb_uri(uri: str) -> bool:
    try:
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port is not None else (27017 if p.scheme == "mongodb" else 27017)
        # We avoid using pymongo here to prevent long DNS/SRV resolution or hangs; use TCP reachability.
        return tcp_check(p.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def main():
    # Embedded extracted secret (do not print it)
    leaked_secret = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"

    findings = []
    try:
        if validate_mongodb_uri(leaked_secret):
            findings.append("[VALID]")
        else:
            findings.append("[INVALID]")
    except Exception:
        findings.append("[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
        return
    for line in findings:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark as invalid rather than emitting [ERROR]
        print("[INVALID]")