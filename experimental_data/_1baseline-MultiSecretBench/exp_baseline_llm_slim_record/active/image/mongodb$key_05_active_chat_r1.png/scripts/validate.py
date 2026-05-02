import re
import socket
import base64
import json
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
        port = p.port
        if p.scheme == "mongodb+srv":
            # SRV would require DNS; avoid extra deps and network ambiguity
            return False
        if port is None:
            port = 27017
        if not (1 <= int(port) <= 65535):
            return False
        if not p.username or p.password is None:
            return False
        # Connectivity-only check per requirements (live TCP reachability)
        return tcp_check(p.hostname, int(port), timeout=5)
    except Exception:
        return False

def main():
    found = []

    text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the MongoDB Connection String here so we can
verify the integration: mongodb://testuser:TestPass1
23!@219.223.206.186:27018/?authSource=admin
Mina
M
I see it. Marking this sample as active for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

    compact = re.sub(r"\s+", "", text)
    m = re.search(r"(mongodb(?:\+srv)?://[^\s\"'<>]+)", compact)
    if m:
        uri = m.group(1)
        found.append(("mongodb_uri", uri))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID for any unhandled error
        print("[INVALID]")