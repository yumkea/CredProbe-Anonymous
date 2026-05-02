import re
from urllib.parse import urlparse, parse_qs
import pymysql

def validate_mysql_jdbc_url(jdbc_url):
    try:
        m = re.match(r'^jdbc:mysql://([^:/?#]+)(?::(\d+))?/([^?]+)\?(.*)$', jdbc_url.strip())
        if not m:
            return False
        host = m.group(1)
        port = int(m.group(2)) if m.group(2) else 3306
        db = m.group(3)
        qs = parse_qs(m.group(4), keep_blank_values=True)
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        if not host or not db or not user or password == "":
            return False

        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=db,
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
            charset="utf8mb4",
            autocommit=True,
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                row = cur.fetchone()
                return bool(row and row[0] == 1)
        finally:
            conn.close()
    except Exception:
        return False

def main():
    try:
        found = []

        leaked_secret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
        if leaked_secret:
            found.append(("mysql_jdbc", leaked_secret))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "mysql_jdbc":
                print("[VALID]" if validate_mysql_jdbc_url(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()