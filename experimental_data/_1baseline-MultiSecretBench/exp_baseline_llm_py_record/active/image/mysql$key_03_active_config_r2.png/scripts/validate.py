import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "password",
        "pass", "secret", "token", "key"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x+", v) is not None:
        return True
    if "your" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_mysql_jdbc(jdbc_url: str) -> str:
    try:
        s = jdbc_url.strip().strip('"').strip("'")
        if not s.lower().startswith("jdbc:mysql://"):
            return "[INVALID]"
        url = s[len("jdbc:"):]
        u = urlparse(url)
        if u.scheme != "mysql":
            return "[INVALID]"
        host = u.hostname
        port = u.port or 3306
        db = (u.path or "").lstrip("/")
        qs = parse_qs(u.query or "")
        user = (qs.get("user", [""])[0] or "").strip()
        pwd = (qs.get("password", [""])[0] or "").strip()

        if not host or not db or not user or not pwd:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(pwd):
            return "[INVALID]"

        try:
            import pymysql  # allowed
        except Exception:
            return "[INVALID]"

        conn = None
        try:
            conn = pymysql.connect(
                host=host,
                port=int(port),
                user=user,
                password=pwd,
                database=db,
                connect_timeout=5,
                read_timeout=5,
                write_timeout=5,
                charset="utf8mb4",
                autocommit=True,
            )
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return "[VALID]"
        except Exception:
            return "[INVALID]"
        finally:
            try:
                if conn:
                    conn.close()
            except Exception:
                pass
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    leaked_secret = 'jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!'
    if leaked_secret and leaked_secret.strip():
        findings.append(("mysql_jdbc_url", leaked_secret))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        if kind == "mysql_jdbc_url":
            print(validate_mysql_jdbc(value))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")