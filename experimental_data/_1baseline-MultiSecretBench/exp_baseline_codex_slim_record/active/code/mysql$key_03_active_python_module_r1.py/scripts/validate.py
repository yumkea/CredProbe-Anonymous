import re
from urllib.parse import urlparse, parse_qs
import pymysql

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
        return False
    core = jdbc_url[len("jdbc:"):]
    parsed = urlparse(core)
    if parsed.scheme != "mysql" or not parsed.hostname:
        return False
    host = parsed.hostname
    port = parsed.port or 3306
    db = parsed.path.lstrip("/") if parsed.path else ""
    qs = parse_qs(parsed.query or "")
    user = (qs.get("user") or [""])[0]
    password = (qs.get("password") or [""])[0]
    if not user or not password or not db:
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
    results = []
    text = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    mysql_jdbc_pattern = re.compile(r"jdbc:mysql://[^\s'\"<>]+", re.IGNORECASE)
    found = mysql_jdbc_pattern.findall(text)
    for item in found:
        results.append("[VALID]" if validate_mysql_jdbc_url(item) else "[INVALID]")
    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")