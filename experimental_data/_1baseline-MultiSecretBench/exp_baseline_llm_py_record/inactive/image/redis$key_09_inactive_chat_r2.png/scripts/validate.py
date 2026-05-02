import re
import socket
from urllib.parse import urlparse

CONTENT = """Mina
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

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key", "yourtoken",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example",
        "testtoken", "test_token", "sample", "dummy"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "password" in v or "secret" in v):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port or (6379 if p.scheme == "redis" else 6380)
        if port <= 0 or port > 65535:
            return False
        # Basic sanity on password if present
        if p.password is not None:
            if is_placeholder(p.password):
                return False
            if len(p.password) < 4:
                return False
        # Live validation per spec: TCP reachability
        return tcp_check(p.hostname, port, timeout=5.0)
    except Exception:
        return False

def extract_redis_urls(text: str):
    # conservative URL detection
    pattern = re.compile(r'\b(rediss?://[^\s"\'<>`]+)')
    urls = []
    for m in pattern.finditer(text):
        u = m.group(1).rstrip(").,;")
        urls.append(u)
    # de-dup while preserving order
    seen = set()
    out = []
    for u in urls:
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out

def main():
    try:
        found = []

        redis_urls = extract_redis_urls(CONTENT)
        for u in redis_urls:
            found.append(("redis_url", u))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            ok = False
            try:
                if kind == "redis_url":
                    ok = validate_redis_url(value)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # must not crash; print INVALID for any unexpected exception
        print("[INVALID]")

if __name__ == "__main__":
    main()