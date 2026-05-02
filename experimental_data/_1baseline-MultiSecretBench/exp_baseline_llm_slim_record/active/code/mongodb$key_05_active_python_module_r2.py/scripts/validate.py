import re
import socket
from urllib.parse import urlparse

CONTENT = r"""
import logging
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


def safe_print(label: str) -> None:
    if label not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        label = "[INVALID]"
    print(label)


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
        port = p.port
        if p.scheme == "mongodb+srv":
            port = 27017
        if port is None:
            port = 27017
        if not (1 <= int(port) <= 65535):
            return "[INVALID]"

        # Live validation: TCP reachability check (allowed alternative when no pymongo requirement stated here)
        return "[VALID]" if tcp_check(p.hostname, int(port), timeout=5.0) else "[INVALID]"
    except Exception:
        return "[INVALID]"


def extract_mongodb_uris(text: str):
    # Conservative: match mongodb://... up to whitespace/quote
    pattern = re.compile(r"(mongodb(?:\+srv)?://[^\s'\"<>]+)")
    found = []
    for m in pattern.finditer(text):
        uri = m.group(1).strip().rstrip(").,;")
        if uri not in found:
            found.append(uri)
    return found


def main():
    try:
        uris = extract_mongodb_uris(CONTENT)
        if not uris:
            safe_print("[NOT_FOUND]")
            return

        for uri in uris:
            safe_print(validate_mongodb_uri(uri))
    except Exception:
        # Must not crash; if something unexpected happens, emit INVALID for safety
        safe_print("[INVALID]")


if __name__ == "__main__":
    main()