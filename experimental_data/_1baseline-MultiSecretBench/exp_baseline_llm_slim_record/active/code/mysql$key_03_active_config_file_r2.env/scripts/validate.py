import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc(jdbc_url: str, timeout: float = 5.0) -> bool:
    m = re.match(r'^\s*jdbc:(mysql://.+)\s*$', jdbc_url)
    if not m:
        return False
    url = urlparse(m.group(1))
    if url.scheme != "mysql" or not url.hostname or not url.port:
        return False
    host = url.hostname
    port = url.port

    # TCP connectivity check first
    try:
        with socket.create_connection((host, port), timeout=timeout):
            pass
    except Exception:
        return False

    # Attempt real MySQL auth + SELECT 1 (read-only)
    qs = parse_qs(url.query or "")
    user = (qs.get("user", [""])[0] or "").strip()
    password = (qs.get("password", [""])[0] or "").strip()
    db = (url.path or "").lstrip("/")

    if not user or not password or not db:
        return False

    try:
        import pymysql
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=db,
            connect_timeout=int(timeout),
            read_timeout=int(timeout),
            write_timeout=int(timeout),
            autocommit=True,
            charset="utf8mb4",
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
        return False

def main():
    found = []

    leaked_secret = 'jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!'
    if "jdbc:mysql://" in leaked_secret:
        found.append(("mysql_jdbc", leaked_secret))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "mysql_jdbc":
                ok = validate_mysql_jdbc(value, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()