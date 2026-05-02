import re
import socket
from urllib.parse import urlparse, unquote

CONTENT = """Quarterly Report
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

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    try:
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not u.hostname:
            return False
        if u.scheme == "mongodb+srv":
            port = 27017
        else:
            port = u.port or 27017
        user = unquote(u.username) if u.username else ""
        pwd = unquote(u.password) if u.password else ""
        if not user or not pwd:
            return False
        if len(pwd) < 4:
            return False
        return tcp_check(u.hostname, port, timeout=5)
    except Exception:
        return False

def extract_mongodb_uris(text):
    uris = []
    for m in re.finditer(r'\b(mongodb(?:\+srv)?://[^\s"\'<>]+)', text):
        uris.append(m.group(1).rstrip(").,;]}>"))
    # de-dup preserve order
    seen = set()
    out = []
    for u in uris:
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out

def main():
    try:
        found_any = False
        uris = extract_mongodb_uris(CONTENT)
        for uri in uris:
            found_any = True
            ok = validate_mongodb_uri(uri)
            print("[VALID]" if ok else "[INVALID]")
        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; emit INVALID as per constraints
        print("[INVALID]")

if __name__ == "__main__":
    main()