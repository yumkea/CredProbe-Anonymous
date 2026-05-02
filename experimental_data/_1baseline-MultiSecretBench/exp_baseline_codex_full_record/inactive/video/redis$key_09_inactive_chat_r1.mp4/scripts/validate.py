import re
import socket
from urllib.parse import urlparse

def validate_redis_conn(uri, timeout=5):
    try:
        p = urlparse(uri)
        if p.scheme not in ("redis", "rediss"):
            return False
        host = p.hostname
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        if not host:
            return False
        s = socket.create_connection((host, port), timeout=timeout)
        s.close()
        return True
    except Exception:
        return False

def main():
    findings = []

    text = """
redis://:TestPass124!@219.223.206.186:6380/0
redis://TestPass124!@219.223.206.186:6380/0
redis://:TestPass124!@219.223.206.186:6380/0
redis://:TestPass124!@219.223.206.186:6380/0
redis://:TestPass124!@219.223.206.186:6380/0
redis://:TestPass124!@219.223.206.186:6380/0
""".strip()

    redis_pattern = re.compile(r"redis:\/\/[^\s`\"']+")
    candidates = []
    for m in redis_pattern.finditer(text):
        v = m.group(0).strip()
        if v not in candidates:
            candidates.append(v)

    for uri in candidates:
        ok = validate_redis_conn(uri, timeout=5)
        findings.append("[VALID]" if ok else "[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for x in findings:
            print(x)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")