import re
import socket
from urllib.parse import urlparse, parse_qs
import pymysql

def validate_mysql_jdbc(url: str) -> bool:
    m = re.match(r"^jdbc:mysql://([^/:]+)(?::(\d+))?/([^?]+)\?(.*)$", url.strip())
    if not m:
        return False
    host = m.group(1)
    port = int(m.group(2) or 3306)
    db = m.group(3)
    query = m.group(4)
    params = parse_qs(query)
    user = (params.get("user") or [""])[0]
    password = (params.get("password") or [""])[0]
    if not host or not db or not user:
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

def main():
    findings = []
    content = """Connection con = DriverManager.getConnection("jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!","root","");"""

    jdbc_matches = re.findall(r'jdbc:mysql://[^\s"\\]+', content)
    for jdbc in jdbc_matches:
        findings.append(("mysql_jdbc", jdbc))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ftype, value in findings:
        try:
            if ftype == "mysql_jdbc":
                print("[VALID]" if validate_mysql_jdbc(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")