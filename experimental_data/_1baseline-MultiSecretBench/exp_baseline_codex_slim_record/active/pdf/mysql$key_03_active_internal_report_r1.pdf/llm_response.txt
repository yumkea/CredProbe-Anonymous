import re
from urllib.parse import urlparse, parse_qs
import pymysql

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    m = re.match(r'^jdbc:mysql://([^/?#:]+)(?::(\d+))?/([^?]+)\?(.*)$', jdbc_url)
    if not m:
        return False
    host = m.group(1)
    port = int(m.group(2)) if m.group(2) else 3306
    db = m.group(3)
    query = m.group(4)
    params = parse_qs(query, keep_blank_values=True)
    user = params.get("user", [""])[0]
    password = params.get("password", [""])[0]
    if not host or not db or not user or password == "":
        return False
    conn = None
    try:
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=db,
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
            autocommit=True,
        )
        with conn.cursor() as cur:
            cur.execute("SELECT 1")
            row = cur.fetchone()
            return bool(row and row[0] == 1)
    except Exception:
        return False
    finally:
        if conn:
            try:
                conn.close()
            except Exception:
                pass

if __name__ == "__main__":
    try:
        findings = [
            ("mysql_jdbc", "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!")
        ]

        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "mysql_jdbc":
                    print("[VALID]" if validate_mysql_jdbc_url(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")