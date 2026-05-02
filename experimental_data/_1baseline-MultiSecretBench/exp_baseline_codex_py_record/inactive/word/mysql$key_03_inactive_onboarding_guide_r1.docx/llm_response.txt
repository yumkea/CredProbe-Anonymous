import re
from urllib.parse import urlparse, parse_qs
import pymysql

def validate_mysql_jdbc(jdbc_url):
    try:
        m = re.match(r"^jdbc:mysql://([^:/?#]+)(?::(\d+))?/([^?]+)\?(.*)$", jdbc_url.strip())
        if not m:
            return "[INVALID]"
        host = m.group(1)
        port = int(m.group(2) or 3306)
        db = m.group(3)
        query = m.group(4)
        params = parse_qs(query, keep_blank_values=True)
        user = params.get("user", [""])[0]
        password = params.get("password", [""])[0]
        if not host or not db or not user or password == "":
            return "[INVALID]"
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
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return "[VALID]"
        finally:
            conn.close()
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = []
        mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
        findings.append(validate_mysql_jdbc(mysql_jdbc))
        if findings:
            for r in findings:
                print(r)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")