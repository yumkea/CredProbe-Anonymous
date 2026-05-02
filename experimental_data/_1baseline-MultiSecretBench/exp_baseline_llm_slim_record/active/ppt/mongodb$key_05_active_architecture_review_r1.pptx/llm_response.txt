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
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        host = p.hostname
        port = p.port or (27017 if p.scheme == "mongodb" else 27017)
        user = p.username
        pwd = p.password

        if not host:
            return False

        if user is not None:
            user = unquote(user)
        if pwd is not None:
            pwd = unquote(pwd)

        if user is not None and len(user) == 0:
            return False
        if pwd is not None and len(pwd) == 0:
            return False

        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def main():
    found = []

    text = """Architecture Review
Project: ShadowForge
Secret Type: MongoDB Connection String
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""

    m = re.search(r'\bmongodb(?:\+srv)?://[^\s"\']+', text)
    if m:
        found.append(("mongodb_uri", m.group(0)))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for typ, val in found:
        try:
            if typ == "mongodb_uri":
                sys.stdout.write("[VALID]\n" if validate_mongodb_uri(val) else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)