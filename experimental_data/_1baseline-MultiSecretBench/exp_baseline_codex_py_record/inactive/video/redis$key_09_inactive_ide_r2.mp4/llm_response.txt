import re
from urllib.parse import urlparse
import redis

def validate_redis_connection_string(conn_str: str) -> bool:
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else 6379
        db = 0
        if p.path and p.path.strip("/"):
            try:
                db = int(p.path.strip("/"))
            except Exception:
                return False
        password = p.password
        client = redis.Redis(
            host=p.hostname,
            port=port,
            password=password,
            db=db,
            socket_connect_timeout=5,
            socket_timeout=5,
            ssl=(p.scheme == "rediss"),
            decode_responses=True,
        )
        return bool(client.ping())
    except Exception:
        return False

def main():
    try:
        findings = []
        leaked_secret = "redis://:TestPass124!@219.223.206.186:6380/0"
        if re.match(r"^rediss?://", leaked_secret):
            findings.append(("redis", leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "redis":
                print("[VALID]" if validate_redis_connection_string(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()