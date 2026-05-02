import re
import socket
from urllib.parse import urlparse

def validate_mongodb_uri(uri):
    try:
        if not re.match(r'^mongodb(\+srv)?://', uri):
            return False
        parsed = urlparse(uri)
        if not parsed.hostname:
            return False
        port = parsed.port or 27017
        user_ok = parsed.username is not None and parsed.username != ""
        pass_ok = parsed.password is not None and parsed.password != ""
        if not (user_ok and pass_ok):
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((parsed.hostname, port))
        finally:
            s.close()
        return True
    except Exception:
        return False

def main():
    findings = []
    mongo_uri = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority"
    findings.append(validate_mongodb_uri(mongo_uri))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")