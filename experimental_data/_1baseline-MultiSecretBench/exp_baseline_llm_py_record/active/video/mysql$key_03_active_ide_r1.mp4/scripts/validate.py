import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
            return "[INVALID]"
        url = jdbc_url[len("jdbc:"):]
        p = urlparse(url)
        if p.scheme != "mysql":
            return "[INVALID]"
        host = p.hostname
        port = p.port or 3306
        db = (p.path or "").lstrip("/")
        if not host or not db:
            return "[INVALID]"
        qs = parse_qs(p.query or "")
        user = (qs.get("user") or [""])[0]
        password = (qs.get("password") or [""])[0]
        if not user or not password:
            return "[INVALID]"

        # Live validation: reachability of MySQL TCP port
        return "[VALID]" if tcp_check(host, int(port), timeout=5.0) else "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        text = r"""import logging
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
"""

        # Extract secrets/PII from provided content
        found = []

        # MySQL JDBC URL
        for m in re.finditer(r"jdbc:mysql://[^\s'\"`<>]+", text):
            found.append(("mysql_jdbc", m.group(0)))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            if kind == "mysql_jdbc":
                print(validate_mysql_jdbc_url(val))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()