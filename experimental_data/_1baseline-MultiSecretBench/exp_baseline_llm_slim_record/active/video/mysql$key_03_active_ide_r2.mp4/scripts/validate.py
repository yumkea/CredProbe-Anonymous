import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    # Format: jdbc:mysql://host:port/db?user=...&password=...
    if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
        return False
    url = jdbc_url[len("jdbc:"):]
    p = urlparse(url)
    if p.scheme != "mysql":
        return False
    if not p.hostname or not p.path or p.path == "/":
        return False
    port = p.port or 3306
    qs = parse_qs(p.query or "")
    user = qs.get("user", [""])[0]
    password = qs.get("password", [""])[0]
    user = unquote(user or "")
    password = unquote(password or "")
    if not user or not password:
        return False
    # "Live validation" per constraints: attempt connectivity to host:port (no auth, no write)
    return tcp_check(p.hostname, int(port), timeout=5.0)

def main():
    try:
        content = r"""
import logging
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
        # Extract unique MySQL JDBC URLs
        jdbc_urls = list(dict.fromkeys(re.findall(r"jdbc:mysql://[^\s'\"<>]+", content)))
        if not jdbc_urls:
            print("[NOT_FOUND]")
            return

        for u in jdbc_urls:
            try:
                ok = validate_mysql_jdbc_url(u)
                print("[VALID]" if ok else "[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()