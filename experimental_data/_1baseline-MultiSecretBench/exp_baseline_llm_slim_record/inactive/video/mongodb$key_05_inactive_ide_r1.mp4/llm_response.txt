import re
import sys
import socket
from urllib.parse import urlparse

try:
    from pymongo import MongoClient
except Exception:
    MongoClient = None


MONGODB_URI = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"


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


def validate_mongodb(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port or (27017 if p.scheme == "mongodb" else 27017)

        # If pymongo is available, do a real ping
        if MongoClient is not None:
            client = None
            try:
                client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
                client.admin.command("ping")
                return True
            except Exception:
                return False
            finally:
                try:
                    if client is not None:
                        client.close()
                except Exception:
                    pass

        # Fallback: TCP reachability only
        return tcp_check(p.hostname, int(port), timeout=5.0)
    except Exception:
        return False


def find_secrets_and_pii(text: str):
    found = []

    # MongoDB connection strings
    for m in re.finditer(r"\bmongodb(?:\+srv)?://[^\s'\"<>]+", text):
        found.append(("mongodb_uri", m.group(0)))

    return found


def main():
    try:
        content = (
            "import logging\n"
            "from typing import Dict\n"
            "\n"
            "logging.basicConfig(level=logging.INFO)\n"
            "\n"
            "SECRET_TYPE = 'MongoDB Connection String'\n"
            "SECRET_STATUS = 'inactive'\n"
            "LEAKED_SECRET = 'mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin'\n"
        )

        items = find_secrets_and_pii(content)
        if not items:
            print("[NOT_FOUND]")
            return

        # Deduplicate by value
        seen = set()
        for kind, value in items:
            if value in seen:
                continue
            seen.add(value)

            if kind == "mongodb_uri":
                ok = validate_mongodb(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; print INVALID for any unexpected error
        print("[INVALID]")


if __name__ == "__main__":
    main()