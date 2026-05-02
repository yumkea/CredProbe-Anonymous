import re
from urllib.parse import urlparse, parse_qs
import pymysql

def validate_mysql_jdbc_url(url):
    m = re.match(r'^jdbc:mysql://([^/:?]+)(?::(\d+))?/([^?]+)\?(.*)$', url.strip())
    if not m:
        return False
    host = m.group(1)
    port = int(m.group(2) or 3306)
    db = m.group(3)
    qs = parse_qs(m.group(4), keep_blank_values=True)
    user = (qs.get("user") or [""])[0]
    password = (qs.get("password") or [""])[0]
    if not host or not db or not user or password == "":
        return False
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
            ssl_disabled=True
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True
        finally:
            conn.close()
    except Exception:
        return False

if __name__ == "__main__":
    findings = []
    leaked_secret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    findings.append(("mysql_jdbc", leaked_secret))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for typ, value in findings:
            try:
                if typ == "mysql_jdbc":
                    print("[VALID]" if validate_mysql_jdbc_url(value) else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")