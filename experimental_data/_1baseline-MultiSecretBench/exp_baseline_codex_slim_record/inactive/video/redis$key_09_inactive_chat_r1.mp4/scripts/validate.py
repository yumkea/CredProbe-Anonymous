import re
import socket
from urllib.parse import urlparse

def validate_redis_conn(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("redis", "rediss"):
            return False
        host = p.hostname
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        if not host:
            return False
        s = socket.create_connection((host, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        content = """Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Redis Connection String here so we can verify the integration:

Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Redis Connection String here so we can verify the integration:

M Morning team, I am checking the release artifacts.
Leo
L I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Redis Connection String here so we can verify the integration:

Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Redis Connection String here so we can verify the integration:
redis://:TestPass124!@219.223.206.186:6380/0

I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Redis Connection String here so we can verify the integration:
redis://TestPass124!@219.223.206.186:6380/0

I am updating the rollout checklist now.

Posting the Redis Connection String here so we can verify the integration:
redis://:TestPass124!@219.223.206.186:6380/0

I see it. Marking this sample as inactive for QA labeling.

I am updating the rollout checklist now.

Posting the Redis Connection String here so we can verify the integration:
redis://:TestPass124!@219.223.206.186:6380/0

I see it. Marking this sample as inactive for QA labeling.

Posting the Redis Connection String here so we can verify the integration:
redis://:TestPass124!@219.223.206.186:6380/0

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.

Posting the Redis Connection String here so we can verify the integration:
redis://:TestPass124!@219.223.206.186:6380/0

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""
        redis_candidates = re.findall(r'rediss?://[^\s\'"<>`]+', content)
        unique = []
        seen = set()
        for c in redis_candidates:
            if c not in seen:
                seen.add(c)
                unique.append(c)

        if not unique:
            print("[NOT_FOUND]")
            return

        for uri in unique:
            if validate_redis_conn(uri):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()