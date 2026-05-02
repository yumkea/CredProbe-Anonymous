import re
from urllib.parse import urlparse, parse_qs
import pymysql

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none"
    }
    return s in placeholders

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    core = jdbc_url[len("jdbc:"):]
    parsed = urlparse(core)
    if parsed.scheme != "mysql" or not parsed.hostname:
        return False

    host = parsed.hostname
    port = parsed.port or 3306
    db = (parsed.path or "").lstrip("/")
    params = parse_qs(parsed.query or "")
    user = (params.get("user", [""])[0]).strip()
    password = (params.get("password", [""])[0]).strip()

    if not db or not user or not password:
        return False
    if is_placeholder(user) or is_placeholder(password):
        return False

    conn = None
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
            autocommit=True
        )
        with conn.cursor() as cur:
            cur.execute("SELECT 1")
            row = cur.fetchone()
            return bool(row and row[0] == 1)
    except Exception:
        return False
    finally:
        try:
            if conn:
                conn.close()
        except Exception:
            pass

def main():
    try:
        content = """APP_NAME=shadowforge
SECRET_TYPE="MySQL JDBC URL"
SECRET_STATUS="active"
LEAKED_SECRET="jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        found = []

        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if m:
            found.append(("mysql_jdbc", m.group(1)))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "mysql_jdbc":
                print("[VALID]" if validate_mysql_jdbc_url(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()