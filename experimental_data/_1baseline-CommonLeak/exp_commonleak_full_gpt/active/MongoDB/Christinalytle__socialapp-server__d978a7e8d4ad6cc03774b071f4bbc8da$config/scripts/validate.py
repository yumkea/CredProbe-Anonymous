import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (27017 if p.scheme == "mongodb" else 27017)
        return tcp_check(p.hostname, port, timeout=5.0)
    except Exception:
        return False

def is_placeholder(s):
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "<placeholder>", "placeholder", "example", "sample", "test",
        "xxx", "xxxx", "xxxxx", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_generic_secret(value):
    try:
        if is_placeholder(value):
            return False
        if len(value.strip()) < 8:
            return False
        return True
    except Exception:
        return False

def main():
    findings = []

    mongo_uri = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority"
    secret_key = "some very secret key"

    # MongoDB connection string: live validation via TCP reachability to host:port
    findings.append(("mongodb_uri", mongo_uri, validate_mongodb_uri))

    # Generic secret key: format/placeholder validation
    findings.append(("secret_key", secret_key, validate_generic_secret))

    if not findings:
        print("[NOT_FOUND]")
        return

    for _, val, validator in findings:
        try:
            ok = bool(validator(val))
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()