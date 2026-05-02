import re
from urllib.parse import urlparse, parse_qs
import pymysql

def validate_mysql_jdbc(jdbc_url):
    try:
        m = re.match(r'^jdbc:mysql://([^/:?#]+)(?::(\d+))?/([^?]+)(?:\?(.*))?$', jdbc_url.strip())
        if not m:
            return False
        host = m.group(1)
        port = int(m.group(2) or 3306)
        db = m.group(3)
        q = m.group(4) or ""
        params = parse_qs(q)
        user = params.get("user", [""])[0]
        password = params.get("password", [""])[0]
        if not host or not db or not user:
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
                cur.fetchone()
        finally:
            conn.close()
        return True
    except Exception:
        return False

def main():
    findings = []

    jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    findings.append(validate_mysql_jdbc(jdbc_url))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")