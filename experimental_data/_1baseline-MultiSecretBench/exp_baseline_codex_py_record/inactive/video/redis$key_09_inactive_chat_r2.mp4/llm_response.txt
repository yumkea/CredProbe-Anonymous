import re
import socket
from urllib.parse import urlparse

def validate_redis_connection_string(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.password is None or p.password == "":
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, p.port))
            return True
        except Exception:
            return False
        finally:
            s.close()
    except Exception:
        return False

def main():
    try:
        content = """Mina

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
        matches = re.findall(r'rediss?://[^\s\'"<>`]+', content)
        if not matches:
            print("[NOT_FOUND]")
            return
        for m in matches:
            if validate_redis_connection_string(m):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()