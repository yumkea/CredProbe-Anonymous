import re
import sys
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
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port
        if port is None:
            port = 27017 if p.scheme == "mongodb" else 27017
        # Require username/password presence for "connection string secret" classification
        if p.username is None or p.password is None:
            return False
        # Basic sanity: avoid placeholders
        user = unquote(p.username or "")
        pwd = unquote(p.password or "")
        if is_placeholder(user) or is_placeholder(pwd):
            return False
        # Live-ish validation allowed: TCP connectivity check
        return tcp_check(p.hostname, int(port), timeout=5)
    except Exception:
        return False

def is_placeholder(val):
    try:
        v = (val or "").strip().lower()
        if not v:
            return True
        placeholders = [
            "changeme", "change_me", "your", "your_key_here", "your_api_key_here",
            "todo", "tbd", "xxx", "xxxx", "example", "test", "password", "pass", "secret",
            "<placeholder>", "placeholder", "replace_me", "replace", "dummy"
        ]
        if v in placeholders:
            return True
        if any(tok in v for tok in ["<", ">", "your_", "your-", "replace", "changeme", "example"]):
            return True
        return False
    except Exception:
        return True

def main():
    try:
        found_validations = []

        # Extracted from file content
        leaked_secret = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"

        # Detect MongoDB connection string
        if isinstance(leaked_secret, str) and re.search(r'\bmongodb(\+srv)?://', leaked_secret):
            ok = validate_mongodb_uri(leaked_secret)
            found_validations.append(ok)

        if not found_validations:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for ok in found_validations:
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not raise; print INVALID for any unexpected error
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()