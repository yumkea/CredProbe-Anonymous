import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    except Exception:
        return False
    finally:
        try:
            s.close()
        except Exception:
            pass

def validate_mysql_jdbc_url(jdbc_url):
    m = re.match(r'^\s*jdbc:(mysql://.+)\s*$', jdbc_url, re.IGNORECASE)
    if not m:
        return False
    inner = m.group(1)
    u = urlparse(inner)
    if u.scheme.lower() != "mysql" or not u.hostname:
        return False

    port = u.port or 3306
    qs = parse_qs(u.query or "")
    user = (qs.get("user", [""]) or [""])[0]
    password = (qs.get("password", [""]) or [""])[0]

    if not user or not password:
        return False

    if not tcp_check(u.hostname, port, timeout=5):
        return False

    try:
        import pymysql
        conn = pymysql.connect(
            host=u.hostname,
            port=int(port),
            user=user,
            password=password,
            database=(u.path or "").lstrip("/") or None,
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
            ssl_disabled=True,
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

    mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    found.append(("mysql_jdbc", mysql_jdbc))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "mysql_jdbc":
                ok = validate_mysql_jdbc_url(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")