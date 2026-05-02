import re
import sys
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_conn_str(conn):
    # Parse and minimally validate structure
    u = urlparse(conn)
    if u.scheme not in ("redis", "rediss"):
        return False, None
    if not u.hostname:
        return False, None
    port = u.port or (6379 if u.scheme == "redis" else 6380)
    db = 0
    if u.path and u.path != "/":
        m = re.fullmatch(r"/(\d+)", u.path.strip())
        if not m:
            return False, None
        db = int(m.group(1))
        if db < 0:
            return False, None
    # Password presence is expected here (":password@")
    # urlparse puts password into u.password (percent-decoded); accept non-empty
    if u.password is None or u.password == "":
        return False, None
    return True, (u.hostname, port)

def main():
    found = 0

    redis_conn = "redis://:TestPass123!@219.223.206.186:6380/0"

    # Detect Redis connection string
    if isinstance(redis_conn, str) and redis_conn.startswith(("redis://", "rediss://")):
        found += 1
        try:
            ok, hp = validate_redis_conn_str(redis_conn)
            if not ok or hp is None:
                print("[INVALID]")
            else:
                host, port = hp
                # Live validation per spec: TCP connectivity check
                if tcp_check(host, port, timeout=5):
                    print("[VALID]")
                else:
                    print("[INVALID]")
        except Exception:
            print("[INVALID]")

    if found == 0:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark discovered items invalid if something unexpected happens.
        # If nothing was found before, still output NOT_FOUND to keep exit code 0.
        try:
            print("[NOT_FOUND]")
        except Exception:
            pass
        sys.exit(0)