import socket
from urllib.parse import urlparse

def check_mongodb_uri(uri, timeout=5):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return "[INVALID]"
        if not p.hostname:
            return "[INVALID]"
        port = p.port if p.port else (27017 if p.scheme == "mongodb" else 27017)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        try:
            s.connect((p.hostname, port))
            return "[VALID]"
        finally:
            s.close()
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = [
            ("mongodb_uri", "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority")
        ]

        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "mongodb_uri":
                    print(check_mongodb_uri(value))
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")