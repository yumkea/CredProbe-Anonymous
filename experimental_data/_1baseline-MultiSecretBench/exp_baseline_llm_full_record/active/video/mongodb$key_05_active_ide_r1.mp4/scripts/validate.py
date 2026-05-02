import socket
import sys
import re
from urllib.parse import urlparse

try:
    from pymongo import MongoClient
except Exception:
    MongoClient = None

MONGO_URI = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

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
        if port <= 0 or port > 65535:
            return False

        # Basic embedded credential presence check (secret-like)
        if p.username is None or p.password is None:
            return False

        # Live validation: MongoDB ping (preferred), fallback to TCP connectivity
        if MongoClient is not None:
            try:
                client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
                client.admin.command("ping")
                return True
            except Exception:
                return False
        else:
            return tcp_check(p.hostname, port, timeout=5.0)
    except Exception:
        return False

def extract_candidates(text: str):
    # Here the file content has a single unique URI repeated; still, extract robustly.
    pattern = re.compile(r"(mongodb(?:\+srv)?://[^\s'\"<>]+)")
    return list(dict.fromkeys(pattern.findall(text)))

def main():
    try:
        file_text = (
            "import logging\n"
            "from typing import Dict\n\n"
            "logging.basicConfig(level=logging.INFO)\n\n"
            "SECRET_TYPE = 'MongoDB Connection String'\n"
            "SECRET_STATUS = 'active'\n"
            "LEAKED_SECRET = 'mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin'\n"
        )
        candidates = extract_candidates(file_text)
        if not candidates:
            print("[NOT_FOUND]")
            return

        any_printed = False
        for uri in candidates:
            any_printed = True
            ok = validate_mongodb_uri(uri)
            print("[VALID]" if ok else "[INVALID]")

        if not any_printed:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; mark as invalid if something unexpected happens.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()