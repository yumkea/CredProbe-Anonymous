import re
from urllib.parse import urlparse, parse_qs
import pymysql

def validate_mysql_jdbc(url: str) -> bool:
    m = re.match(r'^jdbc:mysql://([^:/?#]+)(?::(\d+))?/([^?]+)\?(.*)$', url.strip())
    if not m:
        return False
    host, port, db, query = m.groups()
    port = int(port) if port else 3306
    params = parse_qs(query, keep_blank_values=True)
    user = params.get("user", [""])[0]
    password = params.get("password", [""])[0]
    if not host or not db or not user or not password:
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
            autocommit=True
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
    try:
        mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
        findings.append(validate_mysql_jdbc(mysql_jdbc))
    except Exception:
        findings.append(False)

    if not findings:
        print("[NOT_FOUND]")
    else:
        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")