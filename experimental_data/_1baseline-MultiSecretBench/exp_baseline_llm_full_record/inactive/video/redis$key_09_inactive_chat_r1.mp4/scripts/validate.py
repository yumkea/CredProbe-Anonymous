import re
import socket
from urllib.parse import urlparse, unquote

FILE_TEXT = r"""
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

def safe_tcp_connect(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        host = p.hostname
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        if not host or port <= 0 or port > 65535:
            return False

        # If URL includes auth, require at least a password
        if p.username is not None or p.password is not None:
            if p.password is None or unquote(p.password).strip() == "":
                return False

        # Live check: port reachable (per requirements)
        return safe_tcp_connect(host, port, timeout=5.0)
    except Exception:
        return False

def extract_redis_urls(text):
    # conservative: match redis/rediss URLs up to whitespace or quote/backtick
    pattern = re.compile(r'\brediss?://[^\s`"\'<>]+')
    found = []
    for m in pattern.finditer(text):
        u = m.group(0).rstrip(').,;]')
        found.append(u)
    # de-duplicate, preserve order
    seen = set()
    uniq = []
    for u in found:
        if u not in seen:
            seen.add(u)
            uniq.append(u)
    return uniq

def main():
    try:
        urls = extract_redis_urls(FILE_TEXT)
        if not urls:
            print("[NOT_FOUND]")
            return

        for u in urls:
            try:
                ok = validate_redis_url(u)
                print("[VALID]" if ok else "[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()