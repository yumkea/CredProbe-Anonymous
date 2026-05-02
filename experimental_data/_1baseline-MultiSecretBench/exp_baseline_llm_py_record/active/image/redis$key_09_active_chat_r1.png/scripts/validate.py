import re
import socket
from urllib.parse import urlparse

FILE_TEXT = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Redis Connection String here so we can
verify the integration:
redis://:TestPass123!@219.223.206.186:6380/0
Mina
M
I see it. Marking this sample as active for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_uri(uri):
    try:
        u = urlparse(uri)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname or not u.port:
            return False
        if u.password is None or u.password == "":
            return False
        if not tcp_check(u.hostname, int(u.port), timeout=5.0):
            return False

        try:
            import redis  # allowed third-party
            r = redis.Redis(
                host=u.hostname,
                port=int(u.port),
                password=u.password,
                db=int((u.path or "/0").lstrip("/").split("/")[0] or "0"),
                socket_timeout=5.0,
                socket_connect_timeout=5.0,
                ssl=(u.scheme == "rediss"),
            )
            return bool(r.ping())
        except Exception:
            return False
    except Exception:
        return False

def extract_redis_uris(text):
    # Conservative URI extraction
    candidates = re.findall(r'\brediss?://[^\s<>"\'`]+', text)
    cleaned = []
    for c in candidates:
        c = c.strip().rstrip(").,;]")
        cleaned.append(c)
    # de-dup preserve order
    seen = set()
    out = []
    for c in cleaned:
        if c not in seen:
            seen.add(c)
            out.append(c)
    return out

def main():
    outputs = []
    try:
        redis_uris = extract_redis_uris(FILE_TEXT)
        for uri in redis_uris:
            ok = validate_redis_uri(uri)
            outputs.append("[VALID]" if ok else "[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        # Must not crash; if something unexpected happens, under-report as INVALID if any detection,
        # otherwise NOT_FOUND.
        if outputs:
            for _ in outputs:
                print("[INVALID]")
        else:
            print("[NOT_FOUND]")

if __name__ == "__main__":
    main()