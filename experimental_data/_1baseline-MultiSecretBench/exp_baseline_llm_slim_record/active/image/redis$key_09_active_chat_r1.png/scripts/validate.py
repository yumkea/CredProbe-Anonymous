import re
import socket
from urllib.parse import urlparse

CONTENT = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Redis Connection String here so we can
verify the integration:
redis://:TestPass123!@219.223.206.186:6380/0
Mina
M
I see it. Marking this sample as active for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(url: str) -> bool:
    try:
        u = urlparse(url)
        if u.scheme != "redis":
            return False
        if not u.hostname or not u.port:
            return False
        if u.port < 1 or u.port > 65535:
            return False
        # Live validation as allowed: TCP connectivity check (safer than auth attempts here)
        return tcp_check(u.hostname, int(u.port), timeout=5.0)
    except Exception:
        return False

def main():
    try:
        found = []
        for m in re.finditer(r'\bredis://[^\s<>"\']+', CONTENT):
            found.append(m.group(0))

        if not found:
            print("[NOT_FOUND]")
            return

        for url in found:
            ok = validate_redis_url(url)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; mark as invalid on unexpected errors
        print("[INVALID]")

if __name__ == "__main__":
    main()