import socket
from urllib.parse import urlparse

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (27017 if p.scheme == "mongodb" else 27017)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
            return True
        except Exception:
            return False
        finally:
            try:
                s.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    try:
        findings = []
        mongodb_uri = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority"
        findings.append(("mongodb", mongodb_uri))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "mongodb":
                print("[VALID]" if validate_mongodb_uri(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()