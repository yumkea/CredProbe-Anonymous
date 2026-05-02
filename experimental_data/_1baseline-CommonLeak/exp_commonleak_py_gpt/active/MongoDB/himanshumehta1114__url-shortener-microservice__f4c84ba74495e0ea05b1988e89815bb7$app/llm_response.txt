import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri, timeout=5):
    try:
        from pymongo import MongoClient
        client = MongoClient(uri, serverSelectionTimeoutMS=int(timeout * 1000), connectTimeoutMS=int(timeout * 1000), socketTimeoutMS=int(timeout * 1000))
        client.admin.command("ping")
        return True
    except Exception:
        return False

def main():
    outputs = []

    # Extracted from file content:
    mongodb_uri = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"

    # Validate MongoDB connection string and live connectivity
    try:
        u = urlparse(mongodb_uri)
        if u.scheme not in ("mongodb", "mongodb+srv") or not u.hostname:
            outputs.append("[INVALID]")
        else:
            port = u.port or (27017 if u.scheme == "mongodb" else 27017)
            if not tcp_check(u.hostname, port, timeout=5):
                outputs.append("[INVALID]")
            else:
                if validate_mongodb_uri(mongodb_uri, timeout=5):
                    outputs.append("[VALID]")
                else:
                    outputs.append("[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")