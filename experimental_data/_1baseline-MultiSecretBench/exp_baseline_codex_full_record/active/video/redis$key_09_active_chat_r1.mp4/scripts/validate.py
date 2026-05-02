import re
from urllib.parse import urlparse
import redis

def validate_redis_conn(conn_str):
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("redis", "rediss"):
            return "[INVALID]"
        if not u.hostname or not u.port:
            return "[INVALID]"
        client = redis.Redis.from_url(conn_str, socket_timeout=5, socket_connect_timeout=5, decode_responses=True)
        ok = client.ping()
        return "[VALID]" if ok else "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        content = """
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
        pattern = r'rediss?://[^\s`"\'<>]+'
        matches = re.findall(pattern, content)
        unique = []
        seen = set()
        for m in matches:
            if m not in seen:
                seen.add(m)
                unique.append(m)

        if not unique:
            print("[NOT_FOUND]")
            return

        for conn in unique:
            print(validate_redis_conn(conn))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()