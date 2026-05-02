import re
from urllib.parse import urlparse, parse_qs
import pymysql

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return "[INVALID]"
        core = jdbc_url[len("jdbc:"):]  # mysql://...
        parsed = urlparse(core)
        host = parsed.hostname
        port = parsed.port or 3306
        db = (parsed.path or "").lstrip("/")
        q = parse_qs(parsed.query)
        user = q.get("user", [None])[0]
        password = q.get("password", [None])[0]

        if not host or not db or not user or password is None:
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
            cursorclass=pymysql.cursors.Cursor,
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

def main():
    findings = []

    text = """
SECRET_TYPE = 'MySQL JDBC URL'
SECRET_STATUS = 'active'
LEAKED_SECRET = 'jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!'
"""

    jdbc_matches = re.findall(r"jdbc:mysql://[^'\"\\s]+", text)
    for m in jdbc_matches:
        findings.append(validate_mysql_jdbc_url(m))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for r in findings:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")