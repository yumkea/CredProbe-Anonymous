import re
import socket
from urllib.parse import urlparse

FILE_TEXT = """Mina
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

def validate_redis_url(url: str, timeout: float = 5.0) -> bool:
    try:
        p = urlparse(url.strip())
        if p.scheme not in ("redis", "rediss"):
            return False
        host = p.hostname
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        if not host:
            return False
        with socket.create_connection((host, port), timeout=timeout) as s:
            s.settimeout(timeout)
            return True
    except Exception:
        return False

def main():
    outputs = []
    try:
        candidates = set(re.findall(r'\bredis://[^\s<>"\']+', FILE_TEXT))
        for url in candidates:
            if validate_redis_url(url):
                outputs.append("[VALID]")
            else:
                outputs.append("[INVALID]")
        if not outputs:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()