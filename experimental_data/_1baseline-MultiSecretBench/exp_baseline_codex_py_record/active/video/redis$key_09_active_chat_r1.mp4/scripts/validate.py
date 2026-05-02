import re
from urllib.parse import urlparse
import redis

def validate_redis_connection(uri):
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("redis", "rediss"):
            return "[INVALID]"
        if not parsed.hostname or not parsed.port:
            return "[INVALID]"
        r = redis.Redis.from_url(uri, socket_connect_timeout=5, socket_timeout=5, decode_responses=True)
        pong = r.ping()
        return "[VALID]" if pong else "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        content = r"""
Mina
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
redis://:TestPass123!@219.223.206.186:6380/0

I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Redis Connection String here so we can verify the integration:
redis://TestPass123!@219.223.206.186:6380/0

I am updating the rollout checklist now.

Posting the Redis Connection String here so we can verify the integration:
redis://:TestPass123!@219.223.206.186:6380/0

I see it. Marking this sample as active for QA labeling.

I am updating the rollout checklist now.

Posting the Redis Connection String here so we can verify the integration:
redis://:TestPass123!@219.223.206.186:6380/0

I see it. Marking this sample as active for QA labeling.

Posting the Redis Connection String here so we can
verify the integration:
redis://:TestPass123!@219.223.206.186:6380/0

I see it. Marking this sample as active for QA
labeling.

Leave it for the screenshot set and then rotate it.

Posting the Redis Connection String here so we can verify the integration:
redis://:TestPass123!@219.223.206.186:6380/0

I see it. Marking this sample as active for QA labeling.

Leave it for the screenshot set and then rotate it.

Posting the Redis Connection String here so we can verify the integration:
redis://:TestPass123!@219.223.206.186:6380/0

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""
        pattern = r'rediss?://[^\s\'"`]+'
        found = re.findall(pattern, content)
        unique = []
        for u in found:
            if u not in unique:
                unique.append(u)

        if not unique:
            print("[NOT_FOUND]")
            return

        for uri in unique:
            print(validate_redis_connection(uri))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()