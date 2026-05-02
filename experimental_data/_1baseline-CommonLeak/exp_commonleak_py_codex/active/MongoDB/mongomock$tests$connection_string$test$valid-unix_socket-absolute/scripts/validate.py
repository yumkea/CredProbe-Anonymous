import socket
from urllib.parse import urlparse

def validate_mongodb_uri(uri):
    try:
        parsed = urlparse(uri)
        if parsed.scheme != "mongodb":
            return False
        host = parsed.hostname
        port = parsed.port or 27017
        if not host:
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((host, port))
            return True
        except Exception:
            return False
        finally:
            s.close()
    except Exception:
        return False

def is_placeholder(value):
    if value is None:
        return True
    v = str(value).strip().lower()
    placeholders = {"xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test"}
    return v in placeholders or len(v) == 0

def validate_generic_secret(value):
    try:
        if is_placeholder(value):
            return False
        return len(str(value)) >= 3
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []

        mongodb_uri = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
        findings.append(validate_mongodb_uri(mongodb_uri))

        findings.append(validate_generic_secret("foo"))
        findings.append(validate_generic_secret("bar"))
        findings.append(validate_generic_secret("TestPass123!"))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for ok in findings:
                print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")