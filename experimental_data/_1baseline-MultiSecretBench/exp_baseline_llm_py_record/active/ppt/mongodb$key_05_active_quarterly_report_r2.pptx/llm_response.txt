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
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        host = p.hostname
        port = p.port or (27017 if p.scheme == "mongodb" else 27017)
        user = unquote(p.username) if p.username else ""
        pwd = unquote(p.password) if p.password else ""
        if not host or not user or not pwd:
            return False
        if not (1 <= port <= 65535):
            return False
        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def main():
    text = """Quarterly Report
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
    found_any = False

    # MongoDB connection string(s)
    mongo_pat = re.compile(r'\bmongodb(?:\+srv)?://[^\s"<>]+', re.IGNORECASE)
    for m in mongo_pat.finditer(text):
        found_any = True
        uri = m.group(0).strip().rstrip(").,;")
        try:
            ok = validate_mongodb_uri(uri)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")