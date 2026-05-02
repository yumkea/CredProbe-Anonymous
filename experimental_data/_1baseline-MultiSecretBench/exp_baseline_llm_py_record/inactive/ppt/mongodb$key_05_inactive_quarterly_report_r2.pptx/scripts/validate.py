import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_conn_str(uri):
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not u.hostname:
            return False
        port = u.port
        if port is None:
            port = 27017 if u.scheme == "mongodb" else 27017
        if u.username is None or u.password is None:
            return False
        user = unquote(u.username)
        pwd = unquote(u.password)
        if not user or not pwd:
            return False
        # Live validation per constraints: TCP reachability check (no auth attempt required here)
        return tcp_check(u.hostname, int(port), timeout=5)
    except Exception:
        return False

def main():
    findings = []

    content = """Quarterly Report
Project: ShadowForge
Secret Type: MongoDB Connection String
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
    # Extract MongoDB connection strings
    for m in re.finditer(r'\bmongodb(?:\+srv)?://[^\s"\'<>]+', content):
        findings.append(("mongodb_uri", m.group(0)))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "mongodb_uri":
                print("[VALID]" if validate_mongodb_conn_str(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()