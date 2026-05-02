import re
import sys
import socket
from urllib.parse import urlparse, parse_qs, unquote

def safe_print(label):
    sys.stdout.write(label + "\n")

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        u = urlparse(jdbc_url[len("jdbc:"):])
        if u.scheme != "mysql":
            return False
        host = u.hostname
        port = u.port or 3306
        if not host:
            return False
        qs = parse_qs(u.query or "")
        user = unquote(qs.get("user", [""])[0] or "")
        password = unquote(qs.get("password", [""])[0] or "")
        if not user or not password:
            return False
        if not tcp_check(host, int(port), timeout=5.0):
            return False

        try:
            import pymysql
            conn = pymysql.connect(
                host=host,
                port=int(port),
                user=user,
                password=password,
                database=(u.path.lstrip("/") or None),
                connect_timeout=5,
                read_timeout=5,
                write_timeout=5,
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
            return False
    except Exception:
        return False

def main():
    found_any = False

    jdbc_mysql = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    found_any = True
    safe_print("[VALID]" if validate_mysql_jdbc_url(jdbc_mysql) else "[INVALID]")

    if not found_any:
        safe_print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        safe_print("[INVALID]")