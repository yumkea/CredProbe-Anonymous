import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your", "your_key", "your_key_here", "yourpassword",
        "password", "pass", "secret", "token", "apikey", "api_key",
        "xxx", "xxxxx", "todo", "tbd", "<placeholder>", "placeholder", "example", "test"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["<", ">", "your_", "your-", "insert_", "replace_", "dummy"]):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(url: str) -> str:
    try:
        if not url or not isinstance(url, str):
            return "[INVALID]"
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return "[INVALID]"
        host = p.hostname
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        if not host or port <= 0 or port > 65535:
            return "[INVALID]"
        pwd = p.password
        if pwd is not None and is_placeholder(pwd):
            return "[INVALID]"
        return "[VALID]" if tcp_reachable(host, port, timeout=5.0) else "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_candidates(text: str):
    cands = []
    for m in re.finditer(r'\bredis(?:s)?://[^\s<>"\']+', text):
        cands.append(("redis_url", m.group(0).strip().rstrip(").,;")))
    return cands

def main():
    text = (
        "Architecture Review\n"
        "Project: ShadowForge\n"
        "Secret Type: Redis Connection String\n"
        "Status Label: inactive\n"
        "Credential Snapshot\n"
        "Reviewers must verify the exact embedded value.\n"
        "Credential: redis://:TestPass124!@219.223.206.186:6380/0\n"
        "Action Items\n"
        "Capture screenshot and archive output.\n"
        "Ensure metadata labels match the embedded credential.\n"
    )

    results = []
    try:
        candidates = extract_candidates(text)
        seen = set()
        for typ, val in candidates:
            key = (typ, val)
            if key in seen:
                continue
            seen.add(key)
            if typ == "redis_url":
                results.append(validate_redis_url(val))
    except Exception:
        results = []

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    main()