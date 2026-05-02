import re
import socket
from urllib.parse import urlparse

def validate_redis_connection_string(conn_str, timeout=5):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        s = socket.create_connection((p.hostname, p.port), timeout=timeout)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        text = """Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Redis Connection String matches
```

```
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.
```

```
M Morning team, I am checking the release artifacts.
Leo
L I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Redis Connection String matches the
```

```text
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Redis Connection String matches the runbook exactly:
redis://:TestPass124!@219.223.206.186:6380/0
```

```
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Redis Connection String matches the runbook exactly:
redis://:TestPass124!@219.223.206.186:6380/0
```

```plaintext
I just pulled the deployment notes for this environment.

Please confirm this Redis Connection String matches the runbook exactly:
redis://:TestPass124!@219.223.206.186:6380/0

I see it. Marking this sample as inactive for QA labeling.
```

```plaintext
Please confirm this Redis Connection String matches the runbook exactly:
redis://:TestPass124!@219.223.206.186:6380/0

Mina
I see it. Marking this sample as inactive for QA labeling.
```

```plaintext
Please confirm this Redis Connection String matches the runbook exactly:
redis://:TestPass124!@219.223.206.186:6380/0

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
```"""
        redis_matches = re.findall(r'rediss?://[^\s\'"`]+', text)
        if not redis_matches:
            print("[NOT_FOUND]")
            return

        for conn in redis_matches:
            ok = validate_redis_connection_string(conn, timeout=5)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()