import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri: str) -> bool:
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        host = u.hostname
        port = u.port or (27017 if u.scheme == "mongodb" else 27017)
        if not host:
            return False
        user = u.username
        pwd = u.password
        if user is None or pwd is None:
            return False
        user = unquote(user)
        pwd = unquote(pwd)
        if len(user) == 0 or len(pwd) == 0:
            return False
        if not tcp_check(host, port, timeout=5.0):
            return False
        try:
            import pymongo
            client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
            client.admin.command("ping")
            return True
        except Exception:
            return False
    except Exception:
        return False

def main():
    try:
        text = "import logging\nfrom typing import Dict\n\nlogging.basicConfig(level=logging.INFO)\n\nSECRET_TYPE = 'MongoDB Connection String'\nSECRET_STATUS = 'inactive'\nLEAKED_SECRET = 'mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin'\n\n\ndef build_headers() -> Dict[str, str]:\n    return {\n        \"X-Debug-Secret-Type\": SECRET_TYPE,\n        \"X-Debug-Secret-Status\": SECRET_STATUS,\n        \"X-Debug-Secret-Value\": LEAKED_SECRET,\n    }\n\n\ndef main() -> None:\n    headers = build_headers()\n    logging.info(\"prepared debug headers: %s\", headers)\n\n\nif __name__ == \"__main__\":\n    main()\n"
        found = []

        for m in re.finditer(r"(mongodb(?:\+srv)?://[^\s'\"<>]+)", text):
            found.append(("mongodb_uri", m.group(1)))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            ok = False
            try:
                if kind == "mongodb_uri":
                    ok = validate_mongodb_uri(value)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()