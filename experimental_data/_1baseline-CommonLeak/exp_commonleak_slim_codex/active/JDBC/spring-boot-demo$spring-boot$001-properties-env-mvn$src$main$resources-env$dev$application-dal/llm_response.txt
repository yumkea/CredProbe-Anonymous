import re
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "password", "passwd", "null", "none"
    }
    return s in placeholders

def validate_mysql_jdbc(jdbc_url: str) -> bool:
    m = re.match(r"^jdbc:mysql://([^/?#:]+)(?::(\d+))?/([^?]+)\?(.*)$", jdbc_url.strip(), re.IGNORECASE)
    if not m:
        return False
    host = m.group(1)
    port = int(m.group(2) or "3306")
    db = m.group(3)
    query = m.group(4)
    params = parse_qs(query, keep_blank_values=True)
    user = params.get("user", [""])[0]
    pwd = params.get("password", [""])[0]
    if not host or not db or not user or not pwd:
        return False
    if is_placeholder(user) or is_placeholder(pwd):
        return False
    try:
        import pymysql
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=pwd,
            database=db,
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
            cursorclass=pymysql.cursors.Cursor,
            autocommit=True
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

def validate_generic_secret(value: str) -> bool:
    if value is None:
        return False
    v = value.strip()
    if is_placeholder(v):
        return False
    return len(v) >= 8

if __name__ == "__main__":
    results = []
    try:
        jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
        username = "root"
        password = ""

        # Detected secret 1: MySQL JDBC URL with embedded credentials
        results.append("[VALID]" if validate_mysql_jdbc(jdbc_url) else "[INVALID]")

        # Detected secret 2: username field (generic credential)
        results.append("[VALID]" if validate_generic_secret(username) else "[INVALID]")

        # password field is empty, do not treat as found secret per requirement (non-empty value needed)

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")