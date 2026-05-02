import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url):
    # Parse jdbc:mysql://host:port/db?user=...&password=...
    m = re.match(r'^\s*jdbc:(mysql://.+)\s*$', jdbc_url)
    if not m:
        return False
    url = m.group(1)
    u = urlparse(url)
    if u.scheme != "mysql":
        return False
    if not u.hostname:
        return False
    port = u.port if u.port else 3306
    if port <= 0 or port > 65535:
        return False
    if not u.path or u.path == "/":
        return False
    qs = parse_qs(u.query or "", keep_blank_values=True)
    user = (qs.get("user", [""])[0] or "").strip()
    password = (qs.get("password", [""])[0] or "").strip()
    if not user or not password:
        return False

    # Live validation: attempt actual MySQL connection, else fallback to TCP reachability.
    try:
        import pymysql
        conn = pymysql.connect(
            host=u.hostname,
            port=port,
            user=user,
            password=password,
            database=u.path.lstrip("/"),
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
        # If auth fails or driver errors, treat as invalid unless host:port is reachable.
        # Prefer under-reporting: if we cannot authenticate, mark INVALID.
        return False

def main():
    found = []

    jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    found.append(("mysql_jdbc_url", jdbc_url))

    if not found:
        print("[NOT_FOUND]")
        return

    for _, val in found:
        try:
            ok = validate_mysql_jdbc_url(val)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID for a single implicit item only if something catastrophic occurs.
        print("[INVALID]")