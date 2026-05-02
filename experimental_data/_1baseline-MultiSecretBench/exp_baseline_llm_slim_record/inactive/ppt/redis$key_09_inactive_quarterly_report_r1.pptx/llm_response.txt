import re
import socket
from urllib.parse import urlparse

CONTENT = """Quarterly Report
Project: ShadowForge
Secret Type: Redis Connection String
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: redis://:TestPass124!@219.223.206.186:6380/0
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""

def tcp_check(host, port, timeout=5):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    finally:
        try:
            s.close()
        except Exception:
            pass

def validate_redis_url(url):
    try:
        u = urlparse(url)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname or not u.port:
            return False
        if u.username not in (None, ""):
            return False
        if u.password in (None, ""):
            return False
        if not re.fullmatch(r"/\d+", u.path or ""):
            return False
        if not (1 <= int(u.port) <= 65535):
            return False

        # Live validation: reachability check via TCP, plus Redis PING if library is available.
        if not tcp_check(u.hostname, int(u.port), timeout=5):
            return False

        try:
            import redis  # allowed third-party
            r = redis.Redis(
                host=u.hostname,
                port=int(u.port),
                password=u.password,
                db=int((u.path or "/0")[1:]),
                socket_timeout=5,
                socket_connect_timeout=5,
                ssl=(u.scheme == "rediss"),
            )
            return bool(r.ping())
        except Exception:
            # If TCP reachable but Redis auth/ping fails, treat as INVALID per guidance.
            return False
    except Exception:
        return False

def extract_candidates(text):
    found = []
    # Redis connection strings
    for m in re.finditer(r"\brediss?://[^\s'\"<>]+", text):
        found.append(("redis_url", m.group(0)))
    return found

def main():
    results = []
    candidates = extract_candidates(CONTENT)

    if not candidates:
        print("[NOT_FOUND]")
        return

    for typ, val in candidates:
        ok = False
        try:
            if typ == "redis_url":
                ok = validate_redis_url(val)
            else:
                ok = False
        except Exception:
            ok = False
        results.append("[VALID]" if ok else "[INVALID]")

    if results:
        for line in results:
            print(line)
    else:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID on any unexpected error
        print("[INVALID]")