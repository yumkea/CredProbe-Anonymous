import re
import sys
import socket
from urllib.parse import urlparse, unquote


def tcp_connect(host, port, timeout=5):
    s = None
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        return True
    except Exception:
        return False
    finally:
        try:
            if s:
                s.close()
        except Exception:
            pass


def validate_redis_url(redis_url):
    try:
        u = urlparse(redis_url)
        if u.scheme not in ("redis", "rediss"):
            return False
        host = u.hostname
        port = u.port if u.port is not None else (6380 if u.scheme == "rediss" else 6379)
        if not host or not isinstance(port, int):
            return False

        # Live validation: attempt Redis PING
        try:
            import redis  # allowed
        except Exception:
            # Fallback: if library missing, only check TCP reachability
            return tcp_connect(host, port, timeout=5)

        password = u.password
        if password is not None:
            password = unquote(password)

        client = redis.Redis(
            host=host,
            port=port,
            password=password,
            socket_timeout=5,
            socket_connect_timeout=5,
            ssl=(u.scheme == "rediss"),
            db=int((u.path or "/0").lstrip("/") or "0"),
            decode_responses=True,
        )
        try:
            return bool(client.ping())
        finally:
            try:
                client.close()
            except Exception:
                pass
    except Exception:
        return False


def main():
    # Extracted from provided file content:
    redis_location = "redis://:TestPass124!@219.223.206.186:6380/0"

    found_any = False
    outputs = []

    # Detect and validate Redis connection string
    if isinstance(redis_location, str) and re.match(r"^rediss?://", redis_location.strip()):
        found_any = True
        try:
            ok = validate_redis_url(redis_location.strip())
            outputs.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    sys.stdout.write("\n".join(outputs) + ("\n" if outputs else ""))
    return


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID instead.
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)