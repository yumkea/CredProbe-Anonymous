import re
from urllib.parse import urlparse
import socket

def validate_mongodb_uri(uri: str) -> bool:
    try:
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        p = urlparse(uri)
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        port = p.port if p.port else (27017 if uri.startswith("mongodb://") else 27017)
        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        content_values = {
            "APP_NAME": "shadowforge",
            "SECRET_TYPE": "MongoDB Connection String",
            "SECRET_STATUS": "inactive",
            "LEAKED_SECRET": "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin",
            "FEATURE_CAPTURE": "true",
            "REQUEST_TIMEOUT": "30",
        }

        findings = []

        leaked = content_values.get("LEAKED_SECRET", "")
        if re.match(r"^mongodb(\+srv)?:\/\/", leaked):
            findings.append(("mongodb", leaked))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, val in findings:
            if ftype == "mongodb":
                print("[VALID]" if validate_mongodb_uri(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()