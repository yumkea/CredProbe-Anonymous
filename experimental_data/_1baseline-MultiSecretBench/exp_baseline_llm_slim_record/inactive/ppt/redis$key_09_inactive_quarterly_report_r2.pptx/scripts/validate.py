import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_", "yourkey", "your-key", "your key",
        "todo", "tbd", "fixme", "example", "sample", "placeholder",
        "<placeholder>", "xxx", "xxxxx", "redacted", "dummy", "test"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if v.startswith(p):
            return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_conn_string(conn: str) -> bool:
    try:
        u = urlparse(conn)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname or u.port is None:
            return False
        if u.username not in (None, ""):
            return False
        if u.password is None or u.password == "":
            return False
        if is_placeholder(u.password):
            return False
        if u.path not in ("", "/") and not re.fullmatch(r"/\d+", u.path or ""):
            return False
        # Live validation: TCP reachability to Redis endpoint
        return tcp_check(u.hostname, int(u.port), timeout=5.0)
    except Exception:
        return False

def main():
    findings = []

    content = """Quarterly Report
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

    # Extract Redis connection strings
    redis_urls = re.findall(r"\brediss?://[^\s\"'<>]+", content)
    for url in redis_urls:
        findings.append(("redis_conn", url))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "redis_conn":
                ok = validate_redis_conn_string(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")