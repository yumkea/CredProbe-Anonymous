import re
import socket
from urllib.parse import urlparse

def validate_redis_conn(uri, timeout=5):
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("redis", "rediss"):
            return False
        host = parsed.hostname
        port = parsed.port or (6380 if parsed.scheme == "rediss" else 6379)
        if not host:
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        try:
            s.connect((host, port))
        finally:
            s.close()
        return True
    except Exception:
        return False

def main():
    text = r"""
Mina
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
redis://:TestPass124!@219.223.206.186:6380/0
```

I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Redis Connection String here so we can verify the integration:
redis://TestPass124!@219.223.206.186:6380/0

```
I am updating the rollout checklist now.

Posting the Redis Connection String here so we can verify the integration:
redis://:TestPass124!@219.223.206.186:6380/0

I see it. Marking this sample as inactive for QA labeling.
```

```plaintext
I am updating the rollout checklist now.

Posting the Redis Connection String here so we can verify the integration:
redis://:TestPass124!@219.223.206.186:6380/0

I see it. Marking this sample as inactive for QA labeling.
```

```markdown
Posting the Redis Connection String here so we can verify the integration:
redis://:TestPass124!@219.223.206.186:6380/0

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
```

```markdown
Posting the Redis Connection String here so we can verify the integration:
redis://:TestPass124!@219.223.206.186:6380/0

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
```
"""
    try:
        pattern = r"redis(?:s)?://[^\s`'\"<>]+"
        matches = re.findall(pattern, text)
        unique = []
        seen = set()
        for m in matches:
            if m not in seen:
                seen.add(m)
                unique.append(m)

        if not unique:
            print("[NOT_FOUND]")
            return

        for uri in unique:
            ok = validate_redis_conn(uri, timeout=5)
            if ok:
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()