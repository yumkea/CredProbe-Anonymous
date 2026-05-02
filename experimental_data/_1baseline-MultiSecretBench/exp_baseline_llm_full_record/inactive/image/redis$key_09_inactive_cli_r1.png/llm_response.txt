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
        "changeme", "change_me", "your_password", "your_pass", "your_key", "your_api_key",
        "your_token", "your_secret", "replace_me", "replace", "todo", "tbd",
        "<placeholder>", "placeholder", "example", "sample", "test", "xxx", "xxxx", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"(x+|y+|a+|b+|c+|0+|1+)", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def parse_redis_url(u: str):
    p = urlparse(u)
    if p.scheme not in ("redis", "rediss"):
        return None
    host = p.hostname
    port = p.port or (6380 if p.scheme == "rediss" else 6379)
    password = p.password
    db = 0
    if p.path and p.path != "/":
        try:
            db = int(p.path.lstrip("/"))
        except Exception:
            db = None
    return {"scheme": p.scheme, "host": host, "port": port, "password": password, "db": db}

def validate_redis_connection_string(u: str) -> bool:
    info = parse_redis_url(u)
    if not info:
        return False
    if not info["host"] or not isinstance(info["port"], int):
        return False
    if info["password"] is not None and is_placeholder(info["password"]):
        return False
    # Live validation: connect and PING
    try:
        import redis  # allowed
        client = redis.Redis(
            host=info["host"],
            port=info["port"],
            password=info["password"],
            db=info["db"] if isinstance(info["db"], int) else 0,
            socket_connect_timeout=5,
            socket_timeout=5,
            ssl=(info["scheme"] == "rediss"),
            decode_responses=False,
        )
        resp = client.ping()
        return bool(resp)
    except Exception:
        return False

def main():
    found_any = False
    outputs = []

    redis_conn = "redis://:TestPass124!@219.223.206.186:6380/0"
    if redis_conn:
        found_any = True
        ok = validate_redis_connection_string(redis_conn)
        outputs.append("[VALID]" if ok else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")