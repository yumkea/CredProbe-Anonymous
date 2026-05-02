import re
import sys
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key", "your_api_key", "yourtoken", "your_token",
        "yourpassword", "your_password", "password", "pass", "secret", "token", "apikey",
        "api_key", "xxx", "xxxx", "todo", "tbd", "example", "sample", "<placeholder>",
        "placeholder", "redacted", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v or "change" in v or "replace" in v:
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(u: str) -> bool:
    try:
        p = urlparse(u)
        if p.scheme not in ("redis", "rediss"):
            return False
        host = p.hostname
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        if not host or not (1 <= int(port) <= 65535):
            return False
        if p.username is not None and p.username != "":
            return False
        if p.password is None or p.password == "" or is_placeholder(p.password):
            return False
        if not tcp_check(host, int(port), timeout=5.0):
            return False
        return True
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

    m = re.search(r"\bredis(?:s)?://[^\s'\"<>]+", text)
    if m:
        found.append(("redis_url", m.group(0)))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, val in found:
        try:
            if kind == "redis_url":
                sys.stdout.write("[VALID]\n" if validate_redis_url(val) else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        sys.stdout.write("[INVALID]\n")
        sys.exit(0)