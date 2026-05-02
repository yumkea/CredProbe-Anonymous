import re
import sys
from urllib.parse import urlparse

def validate_mongodb_uri(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        if p.port is not None and not (1 <= int(p.port) <= 65535):
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username) < 1 or len(p.password) < 1:
            return False
        if re.search(r"\s", uri):
            return False
        return True
    except Exception:
        return False

def main():
    findings = []

    mongo_uri = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"
    findings.append(("[DB_MONGODB_URI]", mongo_uri))

    out = []
    for _, val in findings:
        try:
            if validate_mongodb_uri(val):
                out.append("[VALID]")
            else:
                out.append("[INVALID]")
        except Exception:
            out.append("[INVALID]")

    if not out:
        print("[NOT_FOUND]")
    else:
        sys.stdout.write("\n".join(out) + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")