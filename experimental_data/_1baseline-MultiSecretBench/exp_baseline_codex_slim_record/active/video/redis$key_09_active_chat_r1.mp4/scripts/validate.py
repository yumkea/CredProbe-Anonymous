import re
from urllib.parse import urlparse
import redis

def validate_redis_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        db = 0
        if p.path and p.path.strip("/"):
            try:
                db = int(p.path.strip("/"))
            except Exception:
                return False
        password = p.password
        client = redis.Redis(
            host=p.hostname,
            port=port,
            db=db,
            password=password,
            socket_connect_timeout=5,
            socket_timeout=5,
            ssl=(p.scheme == "rediss"),
            decode_responses=True,
        )
        pong = client.ping()
        return bool(pong)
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
```

```
Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Redis Connection String here so we can verify the integration:
```

```
M Morning team, I am checking the release artifacts.
Leo
L I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Redis Connection String here so we can verify the integration:
```

```plaintext
Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Redis Connection String here so we can verify the integration:
redis://:TestPass123!@219.223.206.186:6380/0
```

I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Redis Connection String here so we can verify the integration:
redis://TestPass123!@219.223.206.186:6380/0

```
I am updating the rollout checklist now.

Posting the Redis Connection String here so we can verify the integration:
redis://:TestPass123!@219.223.206.186:6380/0

I see it. Marking this sample as active for QA labeling.
```

```plaintext
I am updating the rollout checklist now.

Posting the Redis Connection String here so we can verify the integration:
redis://:TestPass123!@219.223.206.186:6380/0

I see it. Marking this sample as active for QA labeling.
```

```plaintext
Posting the Redis Connection String here so we can
verify the integration:
redis://:TestPass123!@219.223.206.186:6380/0

I see it. Marking this sample as active for QA
labeling.

Leave it for the screenshot set and then rotate it.
```

```markdown
Posting the Redis Connection String here so we can verify the integration:
redis://:TestPass123!@219.223.206.186:6380/0

I see it. Marking this sample as active for QA labeling.

Leave it for the screenshot set and then rotate it.
```

```markdown
Posting the Redis Connection String here so we can verify the integration:
redis://:TestPass123!@219.223.206.186:6380/0

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
```"""
        pattern = r"redis(?:s)?://[^\s`\"'<>]+"
        found = re.findall(pattern, content)
        unique = []
        for u in found:
            if u not in unique:
                unique.append(u)

        if not unique:
            print("[NOT_FOUND]")
            return

        for u in unique:
            ok = validate_redis_url(u)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()