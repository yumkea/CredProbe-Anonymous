import re
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "placeholder", "<placeholder>", "example", "test", "sample", "xxx", "redacted"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "replace_me", "insert_", "dummy"]):
        return True
    return False

def validate_redis_url(url: str, timeout: float = 5.0) -> bool:
    # Per spec: for Redis, actually connect and execute PING using redis library.
    try:
        import redis  # allowed third-party
    except Exception:
        return False

    try:
        parsed = urlparse(url)
        if parsed.scheme not in ("redis", "rediss"):
            return False
        if not parsed.hostname:
            return False
        port = parsed.port or (6380 if parsed.scheme == "rediss" else 6379)
        # Create client with short timeouts
        client = redis.Redis.from_url(
            url,
            socket_connect_timeout=timeout,
            socket_timeout=timeout,
            retry_on_timeout=False,
            health_check_interval=0
        )
        resp = client.ping()
        return bool(resp)
    except Exception:
        return False

def main():
    text = """Architecture Review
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
    findings = []

    # Redis connection string detection
    m = re.search(r'\b(rediss?://[^\s\'"]+)', text)
    if m:
        redis_url = m.group(1).strip()
        findings.append(("redis_url", redis_url))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "redis_url":
                if is_placeholder(val):
                    print("[INVALID]")
                else:
                    ok = validate_redis_url(val, timeout=5.0)
                    print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid for any potential finding.
        # If nothing printed due to early crash, print INVALID to keep exit code 0.
        try:
            print("[INVALID]")
        except Exception:
            pass