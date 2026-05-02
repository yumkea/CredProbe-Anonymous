import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def parse_mysql_jdbc_url(jdbc_url: str):
    if not jdbc_url.startswith("jdbc:mysql://"):
        return None
    u = jdbc_url[len("jdbc:"):]  # mysql://...
    parsed = urlparse(u)
    if parsed.scheme != "mysql":
        return None
    host = parsed.hostname
    port = parsed.port or 3306
    db = parsed.path.lstrip("/") if parsed.path else ""
    q = parse_qs(parsed.query or "")
    user = (q.get("user") or [None])[0]
    password = (q.get("password") or [None])[0]
    if not host or not db:
        return None
    return {"host": host, "port": port, "db": db, "user": user, "password": password}

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    info = parse_mysql_jdbc_url(jdbc_url)
    if not info:
        return False
    # Live validation per requirements for "MySQL": at minimum check TCP reachability
    return tcp_check(info["host"], int(info["port"]), timeout=5.0)

def find_secrets(text: str):
    found = []

    # MySQL JDBC URL
    for m in re.finditer(r'jdbc:mysql://[^\s\'"]+', text):
        found.append(("mysql_jdbc_url", m.group(0)))

    return found

def main():
    try:
        file_text = """import logging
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
        items = find_secrets(file_text)

        if not items:
            print("[NOT_FOUND]")
            return

        for typ, val in items:
            ok = False
            try:
                if typ == "mysql_jdbc_url":
                    ok = validate_mysql_jdbc_url(val)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not raise; print INVALID for safety
        print("[INVALID]")

if __name__ == "__main__":
    main()