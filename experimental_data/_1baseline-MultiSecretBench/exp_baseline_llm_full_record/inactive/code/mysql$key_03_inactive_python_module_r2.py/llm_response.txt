import re
import socket
from urllib.parse import urlparse, parse_qs

CONTENT = """import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'MySQL JDBC URL'
SECRET_STATUS = 'inactive'
LEAKED_SECRET = 'jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!'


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

TIMEOUT = 5.0


def safe_print(label: str) -> None:
    if label not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        label = "[INVALID]"
    print(label)


def tcp_reachable(host: str, port: int) -> bool:
    try:
        with socket.create_connection((host, port), timeout=TIMEOUT):
            return True
    except Exception:
        return False


def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    # Format: jdbc:mysql://host:port/db?user=...&password=...
    try:
        if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
            return "[INVALID]"
        u = urlparse(jdbc_url[len("jdbc:"):])  # mysql://...
        if u.scheme != "mysql":
            return "[INVALID]"
        host = u.hostname
        port = u.port or 3306
        db = (u.path or "").lstrip("/")
        qs = parse_qs(u.query or "")
        user = (qs.get("user", [""]) or [""])[0]
        pwd = (qs.get("password", [""]) or [""])[0]
        if not host or not db or not user or not pwd:
            return "[INVALID]"
        # Live validation per requirements: TCP connectivity check
        return "[VALID]" if tcp_reachable(host, int(port)) else "[INVALID]"
    except Exception:
        return "[INVALID]"


def main() -> None:
    results = []

    # Extract MySQL JDBC URLs
    jdbc_candidates = re.findall(r"jdbc:mysql://[^\s'\"<>]+", CONTENT)
    for cand in jdbc_candidates:
        # Strip trailing punctuation if any (conservative)
        cand = cand.rstrip(").,;\"'")
        results.append(validate_mysql_jdbc_url(cand))

    if not results:
        safe_print("[NOT_FOUND]")
        return

    for r in results:
        safe_print(r)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID and exit 0
        safe_print("[INVALID]")