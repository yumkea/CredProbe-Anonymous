import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "todo", "tbd", "example", "<placeholder>", "placeholder", "xxx", "xxxx",
        "test", "password", "pass", "secret", "token", "key"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x+", v):
        return True
    if "your_" in v or "your-" in v:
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
        u = urlparse(url)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname:
            return False
        port = u.port if u.port else (6380 if u.scheme == "rediss" else 6379)
        if port <= 0 or port > 65535:
            return False
        # Require some auth material for "credential" style URLs here
        if u.password is None and u.username is None:
            return False
        if u.password is not None and is_placeholder(u.password):
            return False
        # Live validation: TCP reachability to host:port (as specified for DB categories)
        return tcp_check(u.hostname, port, timeout=5.0)
    except Exception:
        return False

def extract_candidates(text: str):
    cands = []
    # Redis connection string
    for m in re.finditer(r"\b(rediss?://[^\s'\"<>]+)", text):
        cands.append(("redis_url", m.group(1)))
    return cands

def main():
    text = """Quarterly Report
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
    candidates = extract_candidates(text)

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
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")