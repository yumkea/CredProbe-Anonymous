import sys
import re
import socket
from urllib.parse import urlparse

try:
    import redis  # type: ignore
except Exception:
    redis = None

LEAKED_SECRET = "redis://:TestPass124!@219.223.206.186:6380/0"

PLACEHOLDER_RE = re.compile(
    r"^(?:x{3,}|changeme|change_me|your[_-]?(?:api)?key(?:[_-]?here)?|todo|example|test|dummy|null|none|password|pass|secret)$",
    re.IGNORECASE,
)

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'")
    if not v:
        return True
    if PLACEHOLDER_RE.match(v):
        return True
    if "<" in v and ">" in v:
        return True
    return False

def validate_redis_url(url: str, timeout: float = 5.0) -> bool:
    p = urlparse(url)
    if p.scheme not in ("redis", "rediss"):
        return False
    if not p.hostname:
        return False
    port = p.port or (6380 if p.scheme == "rediss" else 6379)

    if redis is None:
        try:
            with socket.create_connection((p.hostname, port), timeout=timeout):
                return True
        except Exception:
            return False

    try:
        client = redis.Redis.from_url(
            url,
            socket_timeout=timeout,
            socket_connect_timeout=timeout,
            ssl=(p.scheme == "rediss"),
            decode_responses=False,
        )
        resp = client.ping()
        return bool(resp)
    except Exception:
        return False

def main() -> None:
    findings = []

    # Detect Redis connection string(s)
    if isinstance(LEAKED_SECRET, str) and LEAKED_SECRET.startswith(("redis://", "rediss://")):
        findings.append(("redis_url", LEAKED_SECRET))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in findings:
        try:
            if kind == "redis_url":
                if is_placeholder(value):
                    sys.stdout.write("[INVALID]\n")
                else:
                    ok = validate_redis_url(value, timeout=5.0)
                    sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; do not output [ERROR]
        sys.stdout.write("[INVALID]\n")
        sys.exit(0)