import re
import socket
from urllib.parse import urlparse

LEAKED_SECRET = "redis://:TestPass124!@219.223.206.186:6380/0"

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        if port <= 0 or port > 65535:
            return False
        # Live check per constraints: TCP reachability to host:port
        return tcp_check(p.hostname, port, timeout=5.0)
    except Exception:
        return False

def detect_secrets(text: str):
    found = []
    for m in re.finditer(r'\bredis://[^\s\'"]+', text):
        found.append(("redis_url", m.group(0)))
    return found

def main():
    try:
        text = (
            "import logging\n"
            "from typing import Dict\n\n"
            "logging.basicConfig(level=logging.INFO)\n\n"
            "SECRET_TYPE = 'Redis Connection String'\n"
            "SECRET_STATUS = 'inactive'\n"
            "LEAKED_SECRET = 'redis://:TestPass124!@219.223.206.186:6380/0'\n\n"
            "def build_headers() -> Dict[str, str]:\n"
            "    return {\n"
            "        \"X-Debug-Secret-Type\": SECRET_TYPE,\n"
            "        \"X-Debug-Secret-Status\": SECRET_STATUS,\n"
            "        \"X-Debug-Secret-Value\": LEAKED_SECRET,\n"
            "    }\n\n"
            "def main() -> None:\n"
            "    headers = build_headers()\n"
            "    logging.info(\"prepared debug headers: %s\", headers)\n\n"
            "if __name__ == \"__main__\":\n"
            "    main()\n"
        )

        items = detect_secrets(text)
        if not items:
            print("[NOT_FOUND]")
            return

        for typ, val in items:
            ok = False
            try:
                if typ == "redis_url":
                    ok = validate_redis_url(val)
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; if something unexpected happens, treat as invalid finding if any,
        # otherwise still return NOT_FOUND to keep exit code 0.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()