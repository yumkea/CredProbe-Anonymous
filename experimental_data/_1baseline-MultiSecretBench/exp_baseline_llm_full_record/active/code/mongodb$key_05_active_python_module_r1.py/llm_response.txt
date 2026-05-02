import re
import sys
import socket
from urllib.parse import urlparse

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb(uri: str) -> bool:
    try:
        from pymongo import MongoClient
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def extract_mongodb_uris(text: str):
    # Conservative extraction: explicit mongodb:// or mongodb+srv:// tokens without spaces/quotes.
    pattern = re.compile(r'\b(mongodb(?:\+srv)?://[^\s\'"]+)', re.IGNORECASE)
    return list(dict.fromkeys(m.group(1) for m in pattern.finditer(text)))

def is_plausible_mongodb_uri(uri: str) -> bool:
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not u.hostname:
            return False
        if u.scheme == "mongodb" and (u.port is None):
            # Allow missing port (defaults to 27017); still plausible.
            return True
        return True
    except Exception:
        return False

def main():
    # Embedded file content (no file I/O permitted)
    content = """import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'MongoDB Connection String'
SECRET_STATUS = 'active'
LEAKED_SECRET = 'mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin'


def build_headers() -> Dict[str, str]:
    return {
        "X-Debug-Secret-Type": SECRET_TYPE,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Value": LEAKED_SECRET,
    }


def main() -> None:
    headers = build_headers()
    logging.info("prepared debug headers: %s", headers)


if __name__ == "__main__":
    main()
"""

    findings = []

    uris = extract_mongodb_uris(content)
    for uri in uris:
        if not is_plausible_mongodb_uri(uri):
            findings.append(False)
            continue

        ok = validate_mongodb(uri)
        if not ok:
            # If auth fails but host is reachable, still mark INVALID (credential unusable).
            # If host not reachable, also INVALID (cannot verify/use).
            try:
                u = urlparse(uri)
                host = u.hostname or ""
                port = u.port if u.port is not None else 27017
                _ = tcp_check(host, int(port), timeout=5.0)
            except Exception:
                pass
        findings.append(ok)

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for ok in findings:
        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for the attempted validations context.
        # If nothing had been found before exception, still treat as INVALID due to runtime issue.
        sys.stdout.write("[INVALID]\n")
        sys.exit(0)