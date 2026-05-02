import re
import socket
from urllib.parse import urlparse

def validate_redis_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.password is None or p.password == "":
            return False
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        text = """Mina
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
        found = []
        redis_matches = re.findall(r'rediss?://[^\s\'"<>]+', text)
        for u in redis_matches:
            found.append(("redis", u))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "redis":
                if validate_redis_url(value):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()