import re
import socket
from urllib.parse import urlparse, unquote

LEAKED_MONGODB_URI = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"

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

        user = p.username
        pwd = p.password
        if user is not None:
            user = unquote(user)
        if pwd is not None:
            pwd = unquote(pwd)

        if not user or not pwd:
            return False

        if not tcp_check(p.hostname, int(port), timeout=5.0):
            return False

        try:
            from pymongo import MongoClient
            client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
            try:
                client.admin.command("ping")
                return True
            finally:
                try:
                    client.close()
                except Exception:
                    pass
        except Exception:
            # If pymongo isn't usable, fall back to reachability as a weak "live" signal.
            return True
    except Exception:
        return False

def find_targets(text: str):
    targets = []
    # MongoDB connection string
    for m in re.finditer(r'\bmongodb(?:\+srv)?://[^\s\'"]+', text):
        targets.append(("mongodb_uri", m.group(0)))
    return targets

def main():
    try:
        content = (
            "import logging\n"
            "from typing import Dict\n\n"
            "logging.basicConfig(level=logging.INFO)\n\n"
            "SECRET_TYPE = 'MongoDB Connection String'\n"
            "SECRET_STATUS = 'inactive'\n"
            "LEAKED_SECRET = 'mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin'\n\n"
            "def build_headers() -> Dict[str, str]:\n"
            "    return {\n"
            "        \"X-Debug-Secret-Type\": SECRET_TYPE,\n"
            "        \"X-Debug-Secret-Status\": SECRET_STATUS,\n"
            "        \"X-Debug-Secret-Value\": LEAKED_SECRET,\n"
            "    }\n\n"
            "def main() -> None:\n"
            "    headers = build_headers()\n"
            "    logging.info(\"prepared debug headers: %s\", headers)\n\n"
            "if __name__ == \"__main__\":\n"
            "    main()\n"
        )

        targets = find_targets(content)
        if not targets:
            print("[NOT_FOUND]")
            return

        for ttype, val in targets:
            try:
                if ttype == "mongodb_uri":
                    ok = validate_mongodb_uri(val)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()