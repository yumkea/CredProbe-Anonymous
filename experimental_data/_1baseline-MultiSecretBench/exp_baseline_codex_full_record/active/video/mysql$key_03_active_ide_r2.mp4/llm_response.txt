import socket
from urllib.parse import urlparse, parse_qs
import pymysql

def validate_mysql_jdbc(jdbc_url: str) -> str:
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return "[INVALID]"
        raw = jdbc_url[len("jdbc:"):]
        parsed = urlparse(raw)
        if parsed.scheme != "mysql" or not parsed.hostname:
            return "[INVALID]"
        host = parsed.hostname
        port = parsed.port or 3306
        db = parsed.path.lstrip("/") if parsed.path else ""
        qs = parse_qs(parsed.query or "")
        user = (qs.get("user") or [""])[0]
        password = (qs.get("password") or [""])[0]
        if not user or not password or not db:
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
            charset="utf8mb4",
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
        findings = [
            "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
        ]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for item in findings:
                print(validate_mysql_jdbc(item))
    except Exception:
        print("[INVALID]")