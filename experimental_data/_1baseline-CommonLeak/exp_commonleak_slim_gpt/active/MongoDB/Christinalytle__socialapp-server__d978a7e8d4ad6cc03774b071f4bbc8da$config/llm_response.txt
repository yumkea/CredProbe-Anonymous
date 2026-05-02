import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    try:
        if not isinstance(uri, str) or not uri:
            return False
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port or (27017 if p.scheme == "mongodb" else 27017)
        if port <= 0 or port > 65535:
            return False
        # Live validation per guidance: TCP reachability check to Mongo port
        return tcp_check(p.hostname, port, timeout=5)
    except Exception:
        return False

PLACEHOLDERS = {
    "changeme", "change_me", "change-it", "your_key_here", "your-api-key",
    "yourapikey", "your_api_key", "yourtoken", "your_token", "todo", "tbd",
    "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test"
}

def looks_placeholder(s):
    try:
        v = s.strip().lower()
        v = re.sub(r"[\s\"'`]+", "", v)
        if not v:
            return True
        if v in PLACEHOLDERS:
            return True
        if "your" in v and "key" in v:
            return True
        if "changeme" in v or "todo" in v:
            return True
        if v in ("password", "secret", "token", "apikey", "api_key"):
            return True
        return False
    except Exception:
        return True

def validate_generic_secret(value):
    try:
        if not isinstance(value, str):
            return False
        if looks_placeholder(value):
            return False
        if len(value.strip()) < 8:
            return False
        return True
    except Exception:
        return False

def main():
    findings = []

    mongodb_uri = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority"
    secret_key = "some very secret key"

    # Detect/validate MongoDB connection string
    if isinstance(mongodb_uri, str) and re.match(r"^mongodb(\+srv)?://", mongodb_uri.strip()):
        ok = False
        try:
            ok = validate_mongodb_uri(mongodb_uri.strip())
        except Exception:
            ok = False
        findings.append("[VALID]" if ok else "[INVALID]")

    # Detect/validate generic secret (SECRET_KEY)
    if isinstance(secret_key, str) and secret_key.strip():
        ok = False
        try:
            ok = validate_generic_secret(secret_key)
        except Exception:
            ok = False
        findings.append("[VALID]" if ok else "[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for line in findings:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID on any unexpected failure
        print("[INVALID]")