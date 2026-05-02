import re
import sys
import socket
from urllib.parse import urlparse

try:
    import redis  # type: ignore
except Exception:
    redis = None


FILE_CONTENT = r"""import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'Redis Connection String'
SECRET_STATUS = 'inactive'
LEAKED_SECRET = 'redis://:TestPass124!@219.223.206.186:6380/0'

def build_headers() -> Dict[str, str]:
    return {
        "X-Debug-Secret-Type": SECRET_TYPE,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-S"""

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
    "your_token_here", "todo", "tbd", "example", "test", "xxx", "<placeholder>", "placeholder",
}


def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if "your_" in v or "your-" in v:
        return True
    if v.startswith("example"):
        return True
    return False


def extract_redis_urls(text: str):
    # Conservative: only quoted redis URLs
    pat = re.compile(r"""(?i)(['"])(redis(?:s)?://[^'"]+)\1""")
    found = []
    for m in pat.finditer(text):
        found.append(m.group(2))
    # Dedupe while preserving order
    out, seen = [], set()
    for u in found:
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out


def validate_redis_url_live(url: str) -> bool:
    # Live validation: Redis PING. If redis lib unavailable, fallback to TCP connect.
    try:
        pu = urlparse(url)
        if pu.scheme not in ("redis", "rediss"):
            return False
        host = pu.hostname
        port = pu.port or (6380 if pu.scheme == "rediss" else 6379)
        if not host:
            return False

        if redis is not None:
            kwargs = {
                "socket_connect_timeout": 5,
                "socket_timeout": 5,
                "retry_on_timeout": False,
                "health_check_interval": 0,
            }
            client = redis.Redis.from_url(url, **kwargs)
            resp = client.ping()
            return bool(resp)
        else:
            # TCP reachability only
            with socket.create_connection((host, port), timeout=5):
                return True
    except Exception:
        return False


def main():
    labels = []

    # 1) Redis connection string (DB secret)
    redis_urls = extract_redis_urls(FILE_CONTENT)
    for u in redis_urls:
        # Basic sanity: must include host and (optionally) password; avoid placeholders
        try:
            pu = urlparse(u)
            pwd = pu.password or ""
            if pwd and is_placeholder(pwd):
                labels.append("[INVALID]")
                continue
            ok = validate_redis_url_live(u)
            labels.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            labels.append("[INVALID]")

    if not labels:
        print("[NOT_FOUND]")
    else:
        for lab in labels:
            print(lab)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; on any unexpected issue, output INVALID (best-effort)
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)