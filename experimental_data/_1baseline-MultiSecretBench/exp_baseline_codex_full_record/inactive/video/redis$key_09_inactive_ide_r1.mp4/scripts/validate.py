import socket
from urllib.parse import urlparse

try:
    findings = []

    redis_conn = "redis://:TestPass124!@219.223.206.186:6380/0"
    findings.append(("redis", redis_conn))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for kind, value in findings:
            if kind == "redis":
                try:
                    parsed = urlparse(value)
                    if parsed.scheme not in ("redis", "rediss") or not parsed.hostname:
                        print("[INVALID]")
                        continue
                    port = parsed.port or 6379
                    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    s.settimeout(5)
                    try:
                        s.connect((parsed.hostname, port))
                        print("[VALID]")
                    except Exception:
                        print("[INVALID]")
                    finally:
                        s.close()
                except Exception:
                    print("[INVALID]")
            else:
                print("[INVALID]")
except Exception:
    print("[INVALID]")