import re
import socket
from urllib.parse import urlparse

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_connection_string(conn: str) -> str:
    try:
        u = urlparse(conn)
        if u.scheme not in ("redis", "rediss"):
            return "[INVALID]"
        if not u.hostname:
            return "[INVALID]"
        port = u.port if u.port else (6380 if u.scheme == "rediss" else 6379)
        if port < 1 or port > 65535:
            return "[INVALID]"
        # Live validation per requirements: TCP connectivity check for Redis endpoint
        return "[VALID]" if tcp_check(u.hostname, int(port), timeout=5.0) else "[INVALID]"
    except Exception:
        return "[INVALID]"

def main() -> None:
    try:
        text = (
            "import logging\n"
            "from typing import Dict\n"
            "\n"
            "logging.basicConfig(level=logging.INFO)\n"
            "\n"
            "SECRET_TYPE = 'Redis Connection String'\n"
            "SECRET_STATUS = 'active'\n"
            "LEAKED_SECRET = 'redis://:TestPass123!@219.223.206.186:6380/0'\n"
            "\n"
            "\n"
            "def build_headers() -> Dict[str, str]:\n"
            "    return {\n"
            "        \"X-Debug-Secret-Type\": SECRET_TYPE,\n"
            "        \"X-Debug-Secret-Status\": SECRET_STATUS,\n"
            "        \"X-Debug-Secret-Value\": LEAKED_SECRET,\n"
            "    }\n"
            "\n"
            "\n"
            "def main() -> None:\n"
            "    headers = build_headers()\n"
            "    logging.info(\"prepared debug headers: %s\", headers)\n"
            "\n"
            "\n"
            "if __name__ == \"__main__\":\n"
            "    main()\n"
        )

        found = []

        m = re.search(r"LEAKED_SECRET\s*=\s*'([^']+)'", text)
        if m:
            conn = m.group(1).strip()
            if conn.startswith(("redis://", "rediss://")):
                found.append(("redis_conn", conn))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            if kind == "redis_conn":
                print(validate_redis_connection_string(val))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()