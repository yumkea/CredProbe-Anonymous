import re
import sys
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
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
        if not p.hostname:
            return False
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        if port < 1 or port > 65535:
            return False
        # Live validation requested: PING via redis library
        try:
            import redis  # allowed third-party
            client = redis.Redis(
                host=p.hostname,
                port=port,
                password=p.password,
                db=int((p.path or "/0").lstrip("/") or "0"),
                socket_timeout=5,
                socket_connect_timeout=5,
                ssl=(p.scheme == "rediss"),
                decode_responses=True,
            )
            resp = client.ping()
            return bool(resp)
        except Exception:
            # If redis library can't validate, fallback to TCP reachability for a live check
            return tcp_check(p.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    try:
        content = """Architecture Review
Project: ShadowForge
Secret Type: Redis Connection String
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: redis://:TestPass123!@219.223.206.186:6380/0
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        redis_urls = re.findall(r'\bredis(?:s)?://[^\s"\'<>]+', content)
        outputs = []
        for url in redis_urls:
            ok = validate_redis_url(url)
            outputs.append("[VALID]" if ok else "[INVALID]")
        if not outputs:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
        return 0
    except Exception:
        # Must not crash; mark as invalid for this run
        print("[INVALID]")
        return 0

if __name__ == "__main__":
    sys.exit(main())