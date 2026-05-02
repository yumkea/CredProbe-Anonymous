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
        port = p.port if p.port else (27017 if uri.startswith("mongodb://") else 27017)
        if p.username is None or p.password is None:
            return False
        with socket.create_connection((p.hostname, port), timeout=5):
            return True
    except Exception:
        return False

def main():
    findings = []

    content = """mongoose.connect('mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority')"""

    mongo_matches = re.findall(r"mongodb(?:\+srv)?://[^\s'\"`]+", content)
    for m in mongo_matches:
        findings.append(("mongodb", m))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ftype, value in findings:
        try:
            if ftype == "mongodb":
                print("[VALID]" if validate_mongodb_uri(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")