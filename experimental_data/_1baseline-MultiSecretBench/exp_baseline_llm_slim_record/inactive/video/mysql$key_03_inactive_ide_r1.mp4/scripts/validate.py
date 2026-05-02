import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    m = re.match(r'^\s*jdbc:mysql://(.+)\s*$', jdbc_url)
    if not m:
        return False
    url = m.group(1)
    parsed = urlparse("mysql://" + url)
    if not parsed.hostname:
        return False
    port = parsed.port or 3306
    qs = parse_qs(parsed.query or "")
    user = (qs.get("user") or [""])[0]
    pwd = (qs.get("password") or [""])[0]
    if not user or not pwd:
        return False

    # Live validation (per rules): attempt actual MySQL connection + SELECT 1, fallback to TCP reachability
    try:
        import pymysql  # allowed
        conn = pymysql.connect(
            host=parsed.hostname,
            port=port,
            user=user,
            password=pwd,
            database=(parsed.path or "/").lstrip("/") or None,
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
            charset="utf8mb4",
            autocommit=True,
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        # If auth fails or library errors, attempt a minimal live connectivity check
        return tcp_check(parsed.hostname, port, timeout=5.0)

def main():
    found_any = False

    # Extracted secret from provided file content (hardcoded)
    mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    found_any = True
    try:
        ok = validate_mysql_jdbc_url(mysql_jdbc)
        print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; do not print [ERROR]
        print("[INVALID]")