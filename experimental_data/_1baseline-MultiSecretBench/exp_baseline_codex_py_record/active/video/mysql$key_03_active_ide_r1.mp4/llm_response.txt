import re
import socket
from urllib.parse import urlparse, parse_qs
import pymysql

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        core = jdbc_url[len("jdbc:"):]
        parsed = urlparse(core)
        if parsed.scheme != "mysql" or not parsed.hostname or not parsed.port:
            return False

        db = parsed.path.lstrip("/")
        if not db:
            return False

        qs = parse_qs(parsed.query)
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        if not user or not password:
            return False

        sock = socket.create_connection((parsed.hostname, parsed.port), timeout=5)
        sock.close()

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
        with conn.cursor() as cur:
            cur.execute("SELECT 1")
            row = cur.fetchone()
        conn.close()
        return bool(row and row[0] == 1)
    except Exception:
        return False

def main():
    try:
        content = """
LEAKED_SECRET = 'jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!'
"""
        found = re.findall(r"jdbc:mysql://[^'\"\\s]+", content)
        if not found:
            print("[NOT_FOUND]")
            return
        for s in found:
            if validate_mysql_jdbc_url(s):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()