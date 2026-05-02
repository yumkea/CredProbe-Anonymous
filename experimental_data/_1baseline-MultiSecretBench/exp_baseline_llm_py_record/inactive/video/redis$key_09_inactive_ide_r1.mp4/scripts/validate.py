import re
import socket
from urllib.parse import urlparse

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(url: str) -> str:
    try:
        u = urlparse(url)
        if u.scheme not in ("redis", "rediss"):
            return "[INVALID]"
        if not u.hostname:
            return "[INVALID]"
        port = u.port if u.port else (6379 if u.scheme == "redis" else 6380)
        if port <= 0 or port > 65535:
            return "[INVALID]"
        # Live validation requirement: try to connect and PING using redis library; if unavailable, fall back to TCP reachability.
        try:
            import redis  # type: ignore
            client = redis.Redis(
                host=u.hostname,
                port=port,
                username=u.username if u.username else None,
                password=u.password if u.password else None,
                db=int((u.path or "/0").lstrip("/") or "0"),
                ssl=(u.scheme == "rediss"),
                socket_connect_timeout=5,
                socket_timeout=5,
                retry_on_timeout=False,
            )
            try:
                ok = client.ping()
                return "[VALID]" if ok else "[INVALID]"
            except Exception:
                return "[INVALID]"
        except Exception:
            return "[VALID]" if tcp_check(u.hostname, port, timeout=5.0) else "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_secrets(text: str):
    found = []
    for m in re.finditer(r"\b(rediss?://[^\s'\"<>]+)", text):
        found.append(("redis_url", m.group(1)))
    return found

def main():
    text = r"""import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'Redis Connection String'
SECRET_STATUS = 'inactive'
LEAKED_SECRET = 'redis://:TestPass124!@219.223.206.186:6380/0'

def build_headers() -> Dict[str, str]:
    return {
        "X-Debug-Secret-Type": SECRET_TYPE,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status":

```python
import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'Redis Connection String'
SECRET_STATUS = 'inactive'
LEAKED_SECRET = 'redis://:TestPass124!@219.223.206.186:6380/0'

def build_headers() -> Dict[str, str]:
    return {
        "X-Debug-Secret-Type": SECRET_TYPE,
        "X-Debug-Secret-Status": SECRET_STATUS,
    }
```

```python
import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'Redis Connection String'
SECRET_STATUS = 'inactive'
LEAKED_SECRET = 'redis://:TestPass124!@219.223.206.186:6380/0'

def build_headers() -> Dict[str, str]:
    return {
        "X-Debug-Secret-Type": SECRET_TYPE,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Value": LEAKED_SECRET
    }
```

```python
logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'Redis Connection String'
SECRET_STATUS = 'inactive'
LEAKED_SECRET = 'redis://:TestPass124!@219.223.206.186:6380/0'

def build_headers() -> Dict[str, str]:
    return {
        "X-Debug-Secret-Type": SECRET_TYPE,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Value": LEAKED_SECRET,
    }
```

```python
SECRET_TYPE = 'Redis Connection String'
SECRET_STATUS = 'inactive'
LEAKED_SECRET = 'redis://:TestPass124!@219.223.206.186:6380/0'

def build_headers() -> Dict[str, str]:
    return {
        "X-Debug-Secret-Type": SECRET_TYPE,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Value": LEAKED_SECRET,
    }

def main() -> None:
```

```python
8 LEAKED_SECRET = 'redis://:TestPass124!@219.223.206.186:6380/0'

11 def build_headers() -> Dict[str, str]:
12    return {
13        "X-Debug-Secret-Type": SECRET_TYPE,
14        "X-Debug-Secret-Status": SECRET_STATUS,
15        "X-Debug-Secret-Value": LEAKED_SECRET,
16    }

19 def main() -> None:
20    headers = build_headers()
21    logging.info("prepared debug headers: %s", headers)
```

```python
def build_headers() -> Dict[str, str]:
    return {
        "X-Debug-Secret-Type": SECRET_TYPE,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Value": LEAKED_SECRET,
    }

def main() -> None:
    headers = build_headers()
    logging.info("prepared debug headers: %s", headers)

if __name__ == "__main__":
```

```python
13 "X-Debug-Secret-Type": SECRET_TYPE,
14 "X-Debug-Secret-Status": SECRET_STATUS,
15 "X-Debug-Secret-Value": LEAKED_SECRET,
16 }
17
18 def main() -> None:
19    headers = build_headers()
20    logging.info("prepared debug headers: %s", headers)
21
22 if __name__ == "__main__":
23    main()
```

```python
14 "X-Debug-Secret-Status": SECRET_STATUS,
15 "X-Debug-Secret-Value": LEAKED_SECRET,
16 }

17

18

19 def main() -> None:
20     headers = build_headers()
21     logging.info("prepared debug headers: %s", headers)

22

23

24 if __name__ == "__main__":
25     main()
```

```python
15 "X-Debug-Secret-Value": LEAKED_SECRET,
16 }
17
18
19 def main() -> None:
20     headers = build_headers()
21     logging.info("prepared debug headers: %s", headers)
22
23
24 if __name__ == "__main__":
25     main()
26
```"""
    try:
        items = extract_secrets(text)
        if not items:
            print("[NOT_FOUND]")
            return
        seen = set()
        for typ, val in items:
            if val in seen:
                continue
            seen.add(val)
            if typ == "redis_url":
                print(validate_redis_url(val))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()