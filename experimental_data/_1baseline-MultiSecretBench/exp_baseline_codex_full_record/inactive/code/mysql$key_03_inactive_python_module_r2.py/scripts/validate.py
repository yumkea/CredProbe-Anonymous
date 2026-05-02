import re
from urllib.parse import urlparse, parse_qs
import pymysql

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
            return "[INVALID]"
        core = jdbc_url[len("jdbc:"):]
        parsed = urlparse(core)
        if parsed.scheme != "mysql" or not parsed.hostname:
            return "[INVALID]"
        qs = parse_qs(parsed.query or "")
        user = (qs.get("user") or [""])[0]
        password = (qs.get("password") or [""])[0]
        dbname = (parsed.path or "").lstrip("/")
        port = parsed.port or 3306

        if not user or not password or not dbname:
            return "[INVALID]"

        placeholder_re = re.compile(r'^(?:xxx|changeme|your[_-]?key[_-]?here|todo|example|test|placeholder)$', re.I)
        if placeholder_re.match(user) or placeholder_re.match(password):
            return "[INVALID]"

        conn = pymysql.connect(
            host=parsed.hostname,
            port=port,
            user=user,
            password=password,
            database=dbname,
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
            charset="utf8mb4",
            autocommit=True,
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                row = cur.fetchone()
                if row and row[0] == 1:
                    return "[VALID]"
                return "[INVALID]"
        finally:
            conn.close()
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    results = []
    leaked_secret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    results.append(validate_mysql_jdbc_url(leaked_secret))

    if results:
        for r in results:
            print(r)
    else:
        print("[NOT_FOUND]")