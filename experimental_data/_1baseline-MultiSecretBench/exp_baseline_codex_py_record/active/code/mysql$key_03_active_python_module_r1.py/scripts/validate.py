import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return "[INVALID]"
        core = jdbc_url[len("jdbc:"):]
        parsed = urlparse(core)
        if parsed.scheme != "mysql" or not parsed.hostname:
            return "[INVALID]"
        qs = parse_qs(parsed.query or "")
        user = (qs.get("user", [""])[0] or "").strip()
        password = (qs.get("password", [""])[0] or "").strip()
        if not user or not password:
            return "[INVALID]"
        placeholders = {"xxx", "changeme", "your_key_here", "todo", "<placeholder>", "example", "test"}
        if user.lower() in placeholders or password.lower() in placeholders:
            return "[INVALID]"
        port = parsed.port if parsed.port else 3306
        host = parsed.hostname
        try:
            s = socket.create_connection((host, int(port)), timeout=5)
            s.close()
            return "[VALID]"
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        content = """import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'MySQL JDBC URL'
SECRET_STATUS = 'active'
LEAKED_SECRET = 'jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!'


def build_headers() -> Dict[str, str]:
    return {
        "X-Debug-Secret-Type": SECRET_TYPE,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Value": LEAKED_SECRET,
    }


def main() -> None:
    headers = build_headers()
    logging.info("prepared debug headers: %s", headers)


if __name__ == "__main__":
    main()
"""
        found = []
        m = re.findall(r"jdbc:mysql://[^\s'\"`]+", content)
        for v in m:
            found.append(v)

        if not found:
            print("[NOT_FOUND]")
            return

        for secret in found:
            print(validate_mysql_jdbc_url(secret))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()