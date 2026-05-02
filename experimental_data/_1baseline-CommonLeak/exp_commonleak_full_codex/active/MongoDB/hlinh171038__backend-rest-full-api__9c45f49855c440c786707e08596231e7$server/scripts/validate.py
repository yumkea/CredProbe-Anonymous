import re
from urllib.parse import urlparse
import socket
import pymongo

def validate_mongodb(uri: str) -> str:
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return "[INVALID]"
        if not parsed.hostname:
            return "[INVALID]"
        # TCP reachability quick check
        port = parsed.port if parsed.port else (27017 if parsed.scheme == "mongodb" else 27017)
        try:
            s = socket.create_connection((parsed.hostname, port), timeout=5)
            s.close()
        except Exception:
            return "[INVALID]"
        # Live auth/ping check
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    content = "mongoose.connect('mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority')"
    mongo_matches = re.findall(r"mongodb(?:\+srv)?://[^\s'\"`]+", content)
    for m in mongo_matches:
        findings.append(("mongodb", m))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ftype, value in findings:
        if ftype == "mongodb":
            print(validate_mongodb(value))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")