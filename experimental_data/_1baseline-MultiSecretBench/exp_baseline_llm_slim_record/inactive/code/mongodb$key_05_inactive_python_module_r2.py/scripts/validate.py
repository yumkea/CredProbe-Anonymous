import re
import sys
import socket
from urllib.parse import urlparse

def validate_mongodb_uri(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port is not None else (27017 if p.scheme == "mongodb" else 27017)
        if port <= 0 or port > 65535:
            return False
        if p.scheme == "mongodb":
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            try:
                s.settimeout(5)
                s.connect((p.hostname, port))
            finally:
                try:
                    s.close()
                except Exception:
                    pass
        return True
    except Exception:
        return False

def main():
    found = []

    text = "import logging\nfrom typing import Dict\n\nlogging.basicConfig(level=logging.INFO)\n\nSECRET_TYPE = 'MongoDB Connection String'\nSECRET_STATUS = 'inactive'\nLEAKED_SECRET = 'mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin'\n\n\ndef build_headers() -> Dict[str, str]:\n    return {\n        \"X-Debug-Secret-Type\": SECRET_TYPE,\n        \"X-Debug-Secret-Status\": SECRET_STATUS,\n        \"X-Debug-Secret-Value\": LEAKED_SECRET,\n    }\n\n\ndef main() -> None:\n    headers = build_headers()\n    logging.info(\"prepared debug headers: %s\", headers)\n\n\nif __name__ == \"__main__\":\n    main()\n"

    mongo_uris = set(re.findall(r'(mongodb(?:\+srv)?://[^\s\'"]+)', text))
    for uri in sorted(mongo_uris):
        found.append(("mongodb_uri", uri))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in found:
        try:
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(value)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)