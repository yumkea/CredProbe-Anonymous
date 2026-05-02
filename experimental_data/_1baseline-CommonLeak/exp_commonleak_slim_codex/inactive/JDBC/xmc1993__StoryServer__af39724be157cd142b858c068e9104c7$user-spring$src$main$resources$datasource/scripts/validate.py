import re
import pymysql
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc(url, username, password):
    try:
        m = re.match(r"^jdbc:mysql://([^/:?]+)(?::(\d+))?/([^?]+)(?:\?(.*))?$", url.strip())
        if not m:
            return False
        host = m.group(1)
        port = int(m.group(2) or 3306)
        db = m.group(3)
        query = m.group(4) or ""
        qs = parse_qs(query)

        user = username
        pwd = password
        if "user" in qs and qs["user"]:
            user = qs["user"][0]
        if "password" in qs and qs["password"]:
            pwd = qs["password"][0]

        if not user or not pwd:
            return False

        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=pwd,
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
                row = cur.fetchone()
                return bool(row and row[0] == 1)
        finally:
            conn.close()
    except Exception:
        return False

def is_placeholder(value):
    v = (value or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "password", "root", "admin", "your_password"
    }
    return v in placeholders

if __name__ == "__main__":
    results = []

    try:
        jdbc_url = "jdbc:mysql://47.93.242.215:3306/story?useUnicode=true&characterEncoding=utf8"
        jdbc_username = "root"
        jdbc_password = "xmc117014"

        if validate_mysql_jdbc(jdbc_url, jdbc_username, jdbc_password):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")

        # Generic secret check for jdbc.password
        if is_placeholder(jdbc_password) or len(jdbc_password.strip()) < 8:
            results.append("[INVALID]")
        else:
            results.append("[VALID]")

        # Generic secret check for jdbc.username as credential-like value
        if is_placeholder(jdbc_username) or len(jdbc_username.strip()) < 1:
            results.append("[INVALID]")
        else:
            results.append("[VALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")