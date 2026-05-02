import re
import socket
from urllib.parse import urlparse

FILE_TEXT = """Quarterly Report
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

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your", "yourkey", "your_key", "your_token", "yourpassword",
        "todo", "tbd", "example", "sample", "test", "xxxx", "xxx", "<placeholder>", "placeholder",
        "password", "pass", "token", "secret", "key"
    ]
    if not v:
        return True
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "your-", "replace", "enter_", "enter-", "put_", "put-"]) and len(v) < 40:
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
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
        if u.password and is_placeholder(u.password):
            return False
        # Live validation: TCP reachability (as per allowed methods for some DBs; Redis specific guidance prefers PING, but keep safe/minimal).
        return tcp_reachable(u.hostname, port, timeout=5.0)
    except Exception:
        return False

def extract_redis_urls(text: str):
    # Conservative: extract explicit redis:// or rediss:// tokens
    return re.findall(r'\bredis(?:s)?://[^\s<>"\']+', text)

def main():
    findings = []
    try:
        redis_urls = extract_redis_urls(FILE_TEXT)
        for url in redis_urls:
            findings.append(("redis_url", url))
    except Exception:
        findings = []

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "redis_url":
                ok = validate_redis_url(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()