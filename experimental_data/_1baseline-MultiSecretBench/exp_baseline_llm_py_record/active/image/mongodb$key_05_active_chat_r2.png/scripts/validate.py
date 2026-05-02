import re
import socket
from urllib.parse import urlparse, unquote

CONTENT = """Mina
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

def tcp_reachable(host, port, timeout=5):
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

        if p.scheme == "mongodb+srv":
            # SRV requires DNS; avoid external DNS validation; do basic format check only
            return True

        return tcp_reachable(host, port, timeout=5)
    except Exception:
        return False

def main():
    try:
        found = []

        # MongoDB connection string
        mongo_pat = re.compile(r'\bmongodb(?:\+srv)?://[^\s"\'<>]+', re.IGNORECASE)
        for m in mongo_pat.finditer(CONTENT):
            uri = m.group(0).rstrip(").,;")
            found.append(("mongodb_uri", uri))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; treat as invalid finding if anything goes wrong
        print("[INVALID]")

if __name__ == "__main__":
    main()