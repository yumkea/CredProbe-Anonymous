import re
from urllib.parse import urlparse, parse_qs
import pymysql

def validate_mysql_jdbc(jdbc_url):
    try:
        m = re.match(r'^jdbc:mysql://([^/?#:]+)(?::(\d+))?/([^?]+)\?(.*)$', jdbc_url.strip())
        if not m:
            return False
        host = m.group(1)
        port = int(m.group(2) or 3306)
        db = m.group(3)
        query = m.group(4)
        params = parse_qs(query, keep_blank_values=True)
        user = (params.get("user") or [""])[0]
        password = (params.get("password") or [""])[0]
        if not host or not db or not user or password is None:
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
            autocommit=True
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
        findings = []
        jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
        findings.append(("mysql_jdbc", jdbc))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "mysql_jdbc":
                ok = validate_mysql_jdbc(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()