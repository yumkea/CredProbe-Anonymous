import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "placeholder", "null", "none"
    }
    return s in placeholders

def validate_redis_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        if not (1 <= int(port) <= 65535):
            return False
        if p.password is None or len(p.password) == 0:
            return False
        if is_placeholder(p.password):
            return False
        return True
    except Exception:
        return False

def tcp_connectivity(host: str, port: int, timeout: float = 5.0) -> bool:
    s = None
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        return True
    except Exception:
        return False
    finally:
        if s is not None:
            try:
                s.close()
            except Exception:
                pass

if __name__ == "__main__":
    try:
        content_values = {
            "LEAKED_SECRET": "redis://:TestPass124!@219.223.206.186:6380/0"
        }

        findings = []

        redis_val = content_values.get("LEAKED_SECRET", "")
        if re.match(r"^rediss?://", redis_val.strip(), re.IGNORECASE):
            findings.append(("redis", redis_val.strip()))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for typ, val in findings:
                if typ == "redis":
                    if not validate_redis_url(val):
                        print("[INVALID]")
                        continue
                    parsed = urlparse(val)
                    host = parsed.hostname
                    port = parsed.port if parsed.port else (6380 if parsed.scheme == "rediss" else 6379)
                    reachable = tcp_connectivity(host, int(port), timeout=5.0)
                    print("[VALID]" if reachable else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")