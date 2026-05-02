import re
import socket
from urllib.parse import urlparse
from pymongo import MongoClient

def validate_mongodb(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        if p.scheme == "mongodb":
            port = p.port or 27017
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(5)
            try:
                s.connect((p.hostname, port))
            finally:
                s.close()
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False

def main():
    findings = []

    content = "DATABASE=mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin\n# DATABASE=mongodb://localhost/librain_db"

    m = re.search(r'^\s*DATABASE\s*=\s*(mongodb(?:\+srv)?://\S+)', content, re.MULTILINE)
    if m:
        findings.append(("mongodb", m.group(1)))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ftype, value in findings:
        try:
            if ftype == "mongodb":
                print("[VALID]" if validate_mongodb(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")