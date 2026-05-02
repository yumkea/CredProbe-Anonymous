import socket
from urllib.parse import urlparse, parse_qs
import pymysql

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
            return False
        core = jdbc_url[len("jdbc:"):]
        parsed = urlparse(core)
        if parsed.scheme != "mysql" or not parsed.hostname or not parsed.port:
            return False
        qs = parse_qs(parsed.query)
        user = qs.get("user", [None])[0]
        password = qs.get("password", [None])[0]
        db = parsed.path.lstrip("/") if parsed.path else None
        if not user or not password or not db:
            return False

        s = socket.create_connection((parsed.hostname, parsed.port), timeout=5)
        s.close()

        conn = pymysql.connect(
            host=parsed.hostname,
            port=parsed.port,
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

if __name__ == "__main__":
    found = [
        "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    ]
    try:
        if not found:
            print("[NOT_FOUND]")
        else:
            for item in found:
                print("[VALID]" if validate_mysql_jdbc_url(item) else "[INVALID]")
    except Exception:
        for _ in found if found else [None]:
            print("[INVALID]")