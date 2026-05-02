import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v):
    if v is None:
        return True
    s = v.strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "null", "none", "undefined"
    }
    return s in placeholders or s == ""

def validate_mongodb_uri(uri):
    try:
        if not re.match(r"^mongodb(\+srv)?://", uri):
            return False
        p = urlparse(uri)
        if not p.hostname:
            return False
        if p.port is None:
            port = 27017
        else:
            port = p.port
        if p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        # live connectivity check with timeout (non-auth definitive check unavailable without pymongo auth call)
        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    findings = []

    leaked_secret = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"

    if leaked_secret and re.match(r"^mongodb(\+srv)?://", leaked_secret):
        findings.append(("mongodb_conn", leaked_secret))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "mongodb_conn":
                print("[VALID]" if validate_mongodb_uri(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")