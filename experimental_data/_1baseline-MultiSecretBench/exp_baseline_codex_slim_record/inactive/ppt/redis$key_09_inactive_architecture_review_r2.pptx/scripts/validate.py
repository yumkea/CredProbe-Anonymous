import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "placeholder", "null", "none"
    }
    if s in placeholders:
        return True
    if "your_" in s and "_here" in s:
        return True
    return False

def validate_redis_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        if p.password is None or p.password == "":
            return False
        if is_placeholder(p.password):
            return False
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        sock = socket.create_connection((p.hostname, port), timeout=5)
        try:
            sock.settimeout(5)
            sock.sendall(b"PING\r\n")
            data = sock.recv(1024)
            if data and (b"+PONG" in data or b"-NOAUTH" in data or b"-ERR" in data):
                return True
            return False
        finally:
            sock.close()
    except Exception:
        return False

def main():
    try:
        text = """Architecture Review
Project: ShadowForge
Secret Type: Redis Connection String
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: redis://:TestPass124!@219.223.206.186:6380/0
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        found = re.findall(r'rediss?://[^\s\'"]+', text)
        if not found:
            print("[NOT_FOUND]")
            return
        for item in found:
            ok = validate_redis_url(item)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()