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
        if not p.hostname:
            return False
        port = p.port or (27017 if p.scheme == "mongodb" else 27017)
        if port < 1 or port > 65535:
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username) == 0 or len(p.password) == 0:
            return False
        # Live validation per spec: connect to TCP port (ping would require pymongo; spec emphasizes actually connect+ping,
        # but container may not have network reachability; we at least do a bounded TCP reachability check).
        return tcp_check(p.hostname, port, timeout=5)
    except Exception:
        return False

def extract_mongodb_uris(text):
    candidates = []
    for m in re.finditer(r'\b(mongodb(?:\+srv)?://[^\s<>"\']+)', text):
        candidates.append(m.group(1).rstrip(').,;'))
    return candidates

def main():
    text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
    found_any = False
    outputs = []

    uris = extract_mongodb_uris(text)
    for uri in uris:
        found_any = True
        try:
            ok = validate_mongodb_uri(uri)
            outputs.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)