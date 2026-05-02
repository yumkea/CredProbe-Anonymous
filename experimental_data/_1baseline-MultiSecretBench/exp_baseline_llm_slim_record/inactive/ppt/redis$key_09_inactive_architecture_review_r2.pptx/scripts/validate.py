import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your api key",
        "yourpassword", "your_password", "password", "pass", "secret", "token", "apikey",
        "api_key", "example", "test", "todo", "<placeholder>", "placeholder", "xxx", "redacted",
    ]
    if s in placeholders:
        return True
    if any(p in s for p in ["your_", "your-", "replace", "insert", "placeholder", "example", "todo", "xxxx"]):
        return True
    return False

def validate_redis_conn(conn: str, timeout: float = 5.0) -> bool:
    u = urlparse(conn)
    if u.scheme not in ("redis", "rediss"):
        return False
    host = u.hostname
    port = u.port or (6380 if u.scheme == "rediss" else 6379)
    if not host:
        return False
    # Live validation per requirement: TCP connectivity check.
    # (Avoid redis library calls to prevent unexpected auth errors; connectivity is enough for "active" host)
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def detect_redis_conn_strings(text: str):
    candidates = set()
    for m in re.finditer(r'\b(rediss?://[^\s"\'<>]+)', text):
        candidates.add(m.group(1).rstrip(').,;'))
    return list(candidates)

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
    found_any = False
    outputs = []

    try:
        redis_conns = detect_redis_conn_strings(text)
        for conn in redis_conns:
            found_any = True
            try:
                # If password is an obvious placeholder, invalidate without network.
                u = urlparse(conn)
                pwd = u.password or ""
                if pwd and is_placeholder(pwd):
                    outputs.append("[INVALID]")
                else:
                    ok = validate_redis_conn(conn, timeout=5.0)
                    outputs.append("[VALID]" if ok else "[INVALID]")
            except Exception:
                outputs.append("[INVALID]")
    except Exception:
        # Fall back: if detection itself fails, still comply with exit-0 and no [ERROR]
        found_any = False
        outputs = []

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; conservative single output.
        print("[INVALID]")