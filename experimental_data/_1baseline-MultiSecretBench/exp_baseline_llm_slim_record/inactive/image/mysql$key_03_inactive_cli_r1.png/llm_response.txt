import re
import sys
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc(jdbc_url):
    # jdbc:mysql://host:port/db?user=...&password=...
    if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
        return False
    try:
        url = jdbc_url[len("jdbc:"):]  # mysql://...
        u = urlparse(url)
        if u.scheme != "mysql":
            return False
        host = u.hostname
        port = u.port or 3306
        dbname = (u.path or "").lstrip("/")
        qs = parse_qs(u.query or "")
        user = (qs.get("user", [""]) or [""])[0]
        password = (qs.get("password", [""]) or [""])[0]
        if not host or not dbname or not user or not password:
            return False
        if not (1 <= port <= 65535):
            return False

        # Live validation per spec: MySQL should use pymysql to connect and SELECT 1.
        # If driver missing or connect fails due to network/auth, return INVALID.
        try:
            import pymysql  # allowed library
        except Exception:
            return False

        try:
            conn = pymysql.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                database=dbname,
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
            return False
    except Exception:
        return False

def main():
    found = []

    # Embedded extracted value(s) from provided file content
    mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"

    # Detect MySQL JDBC URL
    if re.search(r"\bjdbc:mysql://", mysql_jdbc):
        found.append(("mysql_jdbc", mysql_jdbc))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in found:
        try:
            if kind == "mysql_jdbc":
                ok = validate_mysql_jdbc(value)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; do not print [ERROR]
        print("[INVALID]")