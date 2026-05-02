import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'").strip()
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your_token_here",
        "yourpassword", "password", "pass", "test", "example", "todo", "tbd", "xxx",
        "<placeholder>", "placeholder", "redacted", "dummy"
    ]
    if low in placeholders:
        return True
    if re.fullmatch(r"x{3,}", low):
        return True
    return False

def validate_redis_url(redis_url: str) -> bool:
    u = urlparse(redis_url)
    if u.scheme not in ("redis", "rediss"):
        return False
    host = u.hostname
    port = u.port
    if not host or not port:
        return False
    if port < 1 or port > 65535:
        return False
    if u.username not in (None, ""):
        return False
    if u.path in ("", None):
        db = 0
    else:
        if not re.fullmatch(r"/\d+", u.path):
            return False
        db = int(u.path[1:])
        if db < 0:
            return False
    if u.password is None or u.password == "":
        return False
    if is_placeholder(u.password):
        return False

    try:
        import redis as redis_lib
        client = redis_lib.Redis(
            host=host,
            port=port,
            password=u.password,
            db=db,
            ssl=(u.scheme == "rediss"),
            socket_connect_timeout=5,
            socket_timeout=5,
            retry_on_timeout=False,
        )
        resp = client.ping()
        return bool(resp)
    except Exception:
        return False

def extract_candidates(text: str):
    found = []
    m = re.search(r'LEAKED_SECRET\s*=\s*"(redis://[^"]+)"', text)
    if m:
        found.append(("redis_url", m.group(1)))
    else:
        m2 = re.search(r"LEAKED_SECRET\s*=\s*(redis://\S+)", text)
        if m2:
            found.append(("redis_url", m2.group(1)))
    return found

def main():
    file_text = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="Redis Connection String"
SECRET_STATUS="active"
LEAKED_SECRET="redis://:TestPass123!@219.223.206.186:6380/0"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
    candidates = extract_candidates(file_text)
    if not candidates:
        print("[NOT_FOUND]")
        return

    for typ, val in candidates:
        try:
            if typ == "redis_url":
                ok = validate_redis_url(val)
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