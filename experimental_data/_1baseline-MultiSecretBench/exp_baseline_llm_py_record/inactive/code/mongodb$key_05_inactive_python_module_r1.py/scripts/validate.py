import re
import socket
from urllib.parse import urlparse, unquote

def validate_mongodb_uri(uri: str, timeout: float = 5.0) -> bool:
    # Live validation per spec: connect and ping using pymongo if available.
    try:
        from pymongo import MongoClient
        from pymongo.errors import OperationFailure, ConfigurationError, ServerSelectionTimeoutError, PyMongoError
    except Exception:
        # Fallback: TCP connectivity check to host:port
        try:
            p = urlparse(uri)
            host = p.hostname
            port = p.port or 27017
            if not host:
                return False
            with socket.create_connection((host, port), timeout=timeout):
                return True
        except Exception:
            return False

    try:
        client = MongoClient(uri, serverSelectionTimeoutMS=int(timeout * 1000), connectTimeoutMS=int(timeout * 1000))
        client.admin.command("ping")
        return True
    except (OperationFailure, ConfigurationError, ServerSelectionTimeoutError, PyMongoError, Exception):
        return False

def main():
    try:
        text = (
            "import logging\n"
            "from typing import Dict\n"
            "\n"
            "logging.basicConfig(level=logging.INFO)\n"
            "\n"
            "SECRET_TYPE = 'MongoDB Connection String'\n"
            "SECRET_STATUS = 'inactive'\n"
            "LEAKED_SECRET = 'mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin'\n"
            "\n"
            "\n"
            "def build_headers() -> Dict[str, str]:\n"
            "    return {\n"
            "        \"X-Debug-Secret-Type\": SECRET_TYPE,\n"
            "        \"X-Debug-Secret-Status\": SECRET_STATUS,\n"
            "        \"X-Debug-Secret-Value\": LEAKED_SECRET,\n"
            "    }\n"
            "\n"
            "\n"
            "def main() -> None:\n"
            "    headers = build_headers()\n"
            "    logging.info(\"prepared debug headers: %s\", headers)\n"
            "\n"
            "\n"
            "if __name__ == \"__main__\":\n"
            "    main()\n"
        )

        # Extract MongoDB connection strings from the provided content
        uri_candidates = []
        for m in re.finditer(r"(mongodb(?:\+srv)?://[^\s'\"<>]+)", text):
            uri_candidates.append(m.group(1))

        # De-duplicate while preserving order
        seen = set()
        uris = []
        for u in uri_candidates:
            if u not in seen:
                seen.add(u)
                uris.append(u)

        if not uris:
            print("[NOT_FOUND]")
            return

        for uri in uris:
            # Basic parsing sanity check to reduce false positives
            try:
                p = urlparse(uri)
                if p.scheme not in ("mongodb", "mongodb+srv") or not p.hostname:
                    print("[INVALID]")
                    continue
                # If creds exist, ensure they are not empty/placeholder-ish
                if p.username is not None:
                    user = unquote(p.username or "")
                    pwd = unquote(p.password or "")
                    placeholder = {"", "changeme", "change_me", "yourpassword", "your_password", "password", "xxx", "todo", "example", "test"}
                    if user.strip().lower() in placeholder or pwd.strip().lower() in placeholder:
                        print("[INVALID]")
                        continue
            except Exception:
                print("[INVALID]")
                continue

            ok = validate_mongodb_uri(uri, timeout=5.0)
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not raise; and must not print [ERROR]
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()