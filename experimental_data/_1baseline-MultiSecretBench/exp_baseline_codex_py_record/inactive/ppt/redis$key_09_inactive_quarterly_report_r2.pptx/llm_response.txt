import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "changeme", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "placeholder", "example", "test", "sample", "dummy"
    }
    return s in placeholders

def validate_redis_connection_string(conn: str, timeout: float = 5.0) -> bool:
    try:
        p = urlparse(conn)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.password is None or p.password == "" or is_placeholder(p.password):
            return False
        db_ok = True
        if p.path and p.path != "/":
            db_ok = bool(re.fullmatch(r"/\d+", p.path))
        if not db_ok:
            return False

        sock = socket.create_connection((p.hostname, p.port), timeout=timeout)
        try:
            sock.settimeout(timeout)
            return True
        finally:
            sock.close()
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

    redis_matches = re.findall(r"redis://[^\s\"'<>]+", content)
    for conn in redis_matches:
        findings.append(("redis", conn))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ftype, value in findings:
        try:
            if ftype == "redis":
                ok = validate_redis_connection_string(value)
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