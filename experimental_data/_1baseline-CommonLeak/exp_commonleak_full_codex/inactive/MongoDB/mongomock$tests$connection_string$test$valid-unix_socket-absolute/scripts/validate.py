import re
import socket
from urllib.parse import urlparse

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme != "mongodb":
            return False
        host_part = uri.split("mongodb://", 1)[1]
        host_part = host_part.split("/", 1)[0].split("?", 1)[0]
        if not host_part:
            return False
        return True
    except Exception:
        return False

def try_mongodb_connect(host, port, timeout=5):
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    results = []
    try:
        # Detected credential-bearing MongoDB URI in provided content
        uri = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"
        if validate_mongodb_uri(uri):
            reachable = try_mongodb_connect("219.223.206.186", 27018, timeout=5)
            results.append("[VALID]" if reachable else "[INVALID]")
        else:
            results.append("[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)