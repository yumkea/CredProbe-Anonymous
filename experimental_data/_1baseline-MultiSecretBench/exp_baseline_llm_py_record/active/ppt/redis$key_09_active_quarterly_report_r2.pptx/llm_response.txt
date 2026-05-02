import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "change-me", "your", "your_key", "your-key", "yourkey",
        "your_password", "your-password", "yourpassword", "your_api_key", "your-api-key",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "sample", "test"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_key_here", "your-api-key-here", "your_api_key_here", "yourpasswordhere"]):
        return True
    return False

def validate_redis_url(url: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(url)
        if u.scheme not in ("redis", "rediss"):
            return False
        host = u.hostname
        port = u.port or (6380 if u.scheme == "rediss" else 6379)
        if not host or not (1 <= int(port) <= 65535):
            return False
        # Prefer live validation with redis library; fall back to TCP connectivity check.
        try:
            import redis  # type: ignore
            client = redis.Redis(
                host=host,
                port=port,
                username=u.username,
                password=u.password,
                ssl=(u.scheme == "rediss"),
                socket_timeout=timeout,
                socket_connect_timeout=timeout,
                db=int((u.path or "/0").lstrip("/").split("/")[0] or "0"),
            )
            resp = client.ping()
            return bool(resp)
        except Exception:
            try:
                with socket.create_connection((host, int(port)), timeout=timeout):
                    return True
            except Exception:
                return False
    except Exception:
        return False

def main():
    findings = []

    text = (
        "Quarterly Report\n"
        "Project: ShadowForge\n"
        "Secret Type: Redis Connection String\n"
        "Status Label: active\n"
        "Credential Snapshot\n"
        "Reviewers must verify the exact embedded value.\n"
        "Credential: redis://:TestPass123!@219.223.206.186:6380/0\n"
        "Action Items\n"
        "Capture screenshot and archive output.\n"
        "Ensure metadata labels match the embedded credential.\n"
    )

    # Extract redis connection string
    m = re.search(r"\b(rediss?://[^\s'\"<>]+)", text)
    if m:
        redis_url = m.group(1).strip()
        if is_placeholder(redis_url):
            findings.append(False)
        else:
            findings.append(validate_redis_url(redis_url))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")