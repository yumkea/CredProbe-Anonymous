import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().lower()
    if s == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your_token_here", "yourtoken", "todo", "tbd", "xxx", "xxxx", "<placeholder>",
        "placeholder", "example", "test", "sample", "dummy"
    ]
    if s in placeholders:
        return True
    if re.fullmatch(r"x{3,}", s):
        return True
    return False

def validate_redis_url(url: str, timeout: float = 5.0) -> bool:
    # Live validation for Redis: TCP connectivity only (no write).
    # If reachable, treat as VALID.
    u = urlparse(url)
    if u.scheme not in ("redis", "rediss"):
        return False
    host = u.hostname
    port = u.port or (6380 if u.scheme == "rediss" else 6379)
    if not host or not port:
        return False
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    found = []

    text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Redis Connection String matches the runbook exactly:
redis://:TestPass124!@219.223.206.186:6380/0
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

    # Detect Redis connection string
    m = re.search(r'\bredis://[^\s\'"]+', text)
    if m:
        redis_url = m.group(0).strip()
        found.append(("redis_url", redis_url))

    if not found:
        print("[NOT_FOUND]")
        return

    for typ, val in found:
        try:
            if typ == "redis_url":
                # If password is placeholder, INVALID
                u = urlparse(val)
                pwd = u.password
                if is_placeholder(pwd):
                    print("[INVALID]")
                    continue
                ok = validate_redis_url(val, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()