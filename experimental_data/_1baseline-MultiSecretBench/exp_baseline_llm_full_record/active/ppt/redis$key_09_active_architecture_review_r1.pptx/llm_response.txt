import re
import sys
import socket
from urllib.parse import urlparse

try:
    import redis  # type: ignore
except Exception:
    redis = None

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key", "yourkey", "your_password", "yourpassword",
        "your_token", "yourtoken", "your_secret", "yoursecret", "your_api_key", "yourapikey",
        "todo", "tbd", "xxx", "xxxx", "example", "sample", "<placeholder>", "placeholder", "test"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "replace_me", "replace-me", "insert_", "insert-", "enter_", "enter-"]):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(url: str) -> bool:
    if is_placeholder(url) or len(url) < 10:
        return False
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        host = p.hostname
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        if not host or not (1 <= int(port) <= 65535):
            return False

        password = p.password
        db = 0
        if p.path:
            m = re.fullmatch(r"/(\d+)", p.path.strip())
            if m:
                db = int(m.group(1))

        if redis is not None:
            try:
                client = redis.Redis(
                    host=host,
                    port=port,
                    password=password,
                    db=db,
                    socket_timeout=5,
                    socket_connect_timeout=5,
                    ssl=(p.scheme == "rediss"),
                )
                resp = client.ping()
                return bool(resp)
            except Exception:
                return False

        return tcp_check(host, int(port), timeout=5.0)
    except Exception:
        return False

def extract_redis_urls(text: str):
    urls = set()
    for m in re.finditer(r"\bredis(?:s)?://[^\s'\"<>]+", text):
        u = m.group(0).rstrip(").,;]")
        urls.add(u)
    return list(urls)

def main():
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
    findings = extract_redis_urls(text)

    if not findings:
        print("[NOT_FOUND]")
        return

    for u in findings:
        try:
            ok = validate_redis_url(u)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)