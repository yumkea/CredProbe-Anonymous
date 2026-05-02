import re
import socket
from urllib.parse import urlparse

def validate_redis_url(url: str) -> bool:
    p = urlparse(url)
    if p.scheme not in ("redis", "rediss"):
        return False
    if not p.hostname:
        return False
    port = p.port if p.port is not None else (6380 if p.scheme == "rediss" else 6379)
    if not (1 <= int(port) <= 65535):
        return False
    try:
        s = socket.create_connection((p.hostname, int(port)), timeout=5)
        try:
            s.close()
        except Exception:
            pass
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
I am updating the rollout checklist now.
Posting the Redis Connection String here so we can
verify the integration:
redis://:TestPass124!@219.223.206.186:6380/0
Mina
M
I see it. Marking this sample as inactive for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

    redis_urls = list(dict.fromkeys(re.findall(r'\bredis(?:s)?://[^\s<>"\']+\b', text)))
    for u in redis_urls:
        found.append(("redis_url", u))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "redis_url":
                ok = validate_redis_url(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()