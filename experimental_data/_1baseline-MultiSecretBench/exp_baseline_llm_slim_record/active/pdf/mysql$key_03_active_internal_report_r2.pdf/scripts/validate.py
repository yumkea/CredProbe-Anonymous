import re
import socket
import sys
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url):
    # Parse: jdbc:mysql://host:port/db?user=...&password=...
    if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
        return False

    url = jdbc_url[len("jdbc:"):]  # mysql://...
    u = urlparse(url)
    if u.scheme != "mysql" or not u.hostname or not u.path:
        return False

    dbname = u.path.lstrip("/")
    if not dbname:
        return False

    qs = parse_qs(u.query or "")
    user = (qs.get("user", [""]) or [""])[0]
    pwd = (qs.get("password", [""]) or [""])[0]
    if not user or not pwd:
        return False

    # Live validation: for this category, do real DB auth if possible; otherwise fall back to reachability.
    # Per allowed libs, use pymysql; connect and run SELECT 1.
    try:
        import pymysql
        try:
            conn = pymysql.connect(
                host=u.hostname,
                port=int(u.port or 3306),
                user=user,
                password=pwd,
                database=dbname,
                connect_timeout=5,
                read_timeout=5,
                write_timeout=5,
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
            # If authentication fails, mark invalid. If connection can't be established, also invalid.
            return False
    except Exception:
        # If pymysql isn't available, do a TCP reachability check as best-effort live validation.
        return tcp_check(u.hostname, int(u.port or 3306), timeout=5)

def main():
    try:
        found = []

        # Extracted exact credential from provided file content
        mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
        found.append(("mysql_jdbc_url", mysql_jdbc))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in found:
            ok = False
            try:
                if kind == "mysql_jdbc_url":
                    ok = validate_mysql_jdbc_url(val)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must never crash; print INVALID to avoid non-zero exit.
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()