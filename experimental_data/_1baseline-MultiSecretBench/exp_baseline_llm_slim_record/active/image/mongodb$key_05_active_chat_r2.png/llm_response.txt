import re
import socket
from urllib.parse import urlparse, unquote

def validate_mongodb_uri(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port is not None else (27017 if p.scheme == "mongodb" else 27017)
        user = unquote(p.username) if p.username else ""
        pwd = unquote(p.password) if p.password else ""
        if not user or not pwd:
            return False
        if len(pwd) < 3:
            return False
        if port <= 0 or port > 65535:
            return False
        return True
    except Exception:
        return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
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
Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

    # Extract MongoDB URI(s)
    uri_pattern = re.compile(r'\bmongodb(?:\+srv)?://[^\s<>"\')]+', re.IGNORECASE)
    uris = uri_pattern.findall(text)

    for uri in uris:
        try:
            if not validate_mongodb_uri(uri):
                found.append(False)
                continue
            p = urlparse(uri)
            host = p.hostname
            port = p.port if p.port is not None else 27017
            # Live validation (connectivity check) as required
            ok = tcp_reachable(host, port, timeout=5.0)
            found.append(ok)
        except Exception:
            found.append(False)

    if not found:
        print("[NOT_FOUND]")
        return

    for ok in found:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; treat as invalid result set
        print("[INVALID]")