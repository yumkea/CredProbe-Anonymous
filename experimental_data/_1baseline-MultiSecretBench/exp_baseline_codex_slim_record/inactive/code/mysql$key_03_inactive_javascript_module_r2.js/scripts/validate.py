import re
from urllib.parse import urlparse, parse_qs
import pymysql

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        url = jdbc_url[len("jdbc:"):]
        parsed = urlparse(url)
        if parsed.scheme != "mysql" or not parsed.hostname:
            return False

        qs = parse_qs(parsed.query)
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        db = parsed.path.lstrip("/") if parsed.path else ""
        port = parsed.port or 3306

        if not user or not password or not db:
            return False

        conn = pymysql.connect(
            host=parsed.hostname,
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
                _ = cur.fetchone()
            return True
        finally:
            conn.close()
    except Exception:
        return False

def main():
    findings = []

    content = 'const leakedSecret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!";'
    m = re.search(r'jdbc:mysql://[^\s"\'`]+', content)
    if m:
        jdbc = m.group(0)
        findings.append(("mysql", jdbc))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        if kind == "mysql":
            ok = validate_mysql_jdbc_url(value)
            print("[VALID]" if ok else "[INVALID]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")