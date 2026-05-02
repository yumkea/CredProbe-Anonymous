import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "password", "secret"
    }
    if s in placeholders:
        return True
    if "your_" in s or "placeholder" in s:
        return True
    return False

def validate_redis_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.password is None or p.password == "":
            return False
        if is_placeholder(p.password):
            return False
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        s.settimeout(5)
        s.sendall(b"*1\r\n$4\r\nPING\r\n")
        data = s.recv(128)
        s.close()
        if data.startswith(b"+PONG") or b"NOAUTH" in data or b"ERR" in data:
            return True
        return True
    except Exception:
        return False

def main():
    text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Redis Connection String here so we can
verify the integration:
redis://:TestPass124!@219.223.206.186:6380/0
Mina
M
I see it. Marking this sample as inactive for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it."""
    try:
        findings = re.findall(r'rediss?://[^\s\'"<>]+', text)
        if not findings:
            print("[NOT_FOUND]")
            return
        for f in findings:
            ok = validate_redis_url(f)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()