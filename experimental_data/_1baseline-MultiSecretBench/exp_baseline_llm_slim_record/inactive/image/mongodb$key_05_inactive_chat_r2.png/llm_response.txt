import re
import socket
from urllib.parse import urlparse

def tcp_connect(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not u.hostname:
            return False
        if u.scheme == "mongodb":
            port = u.port or 27017
            if not (1 <= int(port) <= 65535):
                return False
            return tcp_connect(u.hostname, int(port), timeout=5.0)
        else:
            # mongodb+srv would require DNS SRV lookup; do format-only validation.
            return True
    except Exception:
        return False

def main():
    found = []

    text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

    mongo_uris = re.findall(r'\bmongodb(?:\+srv)?://[^\s<>"\'`]+', text)
    for uri in mongo_uris:
        found.append(("mongodb_uri", uri))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        try:
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")