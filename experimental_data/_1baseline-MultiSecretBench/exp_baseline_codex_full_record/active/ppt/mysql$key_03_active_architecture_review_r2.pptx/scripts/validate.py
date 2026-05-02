import re
from urllib.parse import urlparse, parse_qs
import pymysql

def validate_mysql_jdbc(url):
    try:
        if not url.startswith("jdbc:mysql://"):
            return False
        core = url[len("jdbc:"):]
        parsed = urlparse(core)
        if parsed.scheme != "mysql" or not parsed.hostname:
            return False
        host = parsed.hostname
        port = parsed.port or 3306
        db = parsed.path.lstrip("/") if parsed.path else ""
        qs = parse_qs(parsed.query or "")
        user = (qs.get("user") or [""])[0]
        password = (qs.get("password") or [""])[0]
        if not user or not password:
            return False

        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=db if db else None,
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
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

if __name__ == "__main__":
    try:
        content = """Architecture Review
Project: ShadowForge
Secret Type: MySQL JDBC URL
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        m = re.search(r'Credential:\s*(jdbc:mysql://\S+)', content)
        if not m:
            print("[NOT_FOUND]")
        else:
            jdbc_url = m.group(1).strip()
            print("[VALID]" if validate_mysql_jdbc(jdbc_url) else "[INVALID]")
    except Exception:
        print("[INVALID]")