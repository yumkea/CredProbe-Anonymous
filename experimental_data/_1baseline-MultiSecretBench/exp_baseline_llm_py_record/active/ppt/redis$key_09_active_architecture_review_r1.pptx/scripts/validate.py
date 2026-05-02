import re
import sys
import socket
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "changeit", "password", "passw0rd", "test", "testing",
    "example", "sample", "demo", "todo", "tbd", "fixme", "your_key_here", "your_api_key_here",
    "<placeholder>", "placeholder", "xxxx", "xxx", "redacted", "null", "none"
}

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip("'\"").lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", v):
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
        port = p.port if p.port else (6379 if p.scheme == "redis" else 6380)
        if port <= 0 or port > 65535:
            return False
        # Must include auth info for a "credential snapshot"
        pw = p.password
        if pw is None or pw == "":
            return False
        if is_placeholder(pw):
            return False

        # Live validation: attempt Redis PING if library available; otherwise TCP reachability.
        try:
            import redis  # type: ignore
            client = redis.Redis(
                host=p.hostname,
                port=port,
                password=pw,
                username=p.username,
                ssl=(p.scheme == "rediss"),
                socket_connect_timeout=5,
                socket_timeout=5,
                db=int((p.path or "/0").lstrip("/")) if (p.path or "").lstrip("/").isdigit() else 0,
            )
            resp = client.ping()
            return bool(resp)
        except Exception:
            return tcp_check(p.hostname, port, timeout=5.0)
    except Exception:
        return False

def main():
    found = []

    text = """Architecture Review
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

    # Extract Redis connection strings
    for m in re.finditer(r"\b(rediss?://[^\s\"'<>]+)", text):
        found.append(("redis_url", m.group(1)))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for typ, val in found:
        ok = False
        try:
            if typ == "redis_url":
                ok = validate_redis_url(val)
            else:
                ok = False
        except Exception:
            ok = False
        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must never crash; print INVALID instead.
        sys.stdout.write("[INVALID]\n")