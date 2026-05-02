import socket
from urllib.parse import urlparse

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        if p.port is None:
            port = 27017
        else:
            port = p.port
        if not p.username or not p.password:
            return False
        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []
        mongodb_uri = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"
        findings.append(("mongodb", mongodb_uri))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "mongodb":
                    if validate_mongodb_uri(value):
                        print("[VALID]")
                    else:
                        print("[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")