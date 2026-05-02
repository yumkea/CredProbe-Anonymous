import re
import sys
from urllib.parse import urlparse, parse_qs

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "example", "test", "xxx", "<placeholder>", "placeholder", "sample", "dummy"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str, timeout: float = 5.0) -> bool:
    try:
        if not jdbc_url.lower().startswith("jdbc:mysql://"):
            return False
        url = jdbc_url[len("jdbc:"):]  # mysql://...
        u = urlparse(url)
        if u.scheme != "mysql":
            return False
        host = u.hostname
        port = u.port or 3306
        db = (u.path or "").lstrip("/")
        qs = parse_qs(u.query or "")
        user = (qs.get("user", [None])[0] or "").strip()
        password = (qs.get("password", [None])[0] or "").strip()

        if not host or not db or not user or not password:
            return False
        if is_placeholder(user) or is_placeholder(password):
            return False

        import pymysql
        conn = pymysql.connect(
            host=host,
            port=int(port),
            user=user,
            password=password,
            database=db,
            connect_timeout=timeout,
            read_timeout=timeout,
            write_timeout=timeout,
            charset="utf8mb4",
            autocommit=True,
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    found_any = False
    outputs = []

    leaked_secret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    if leaked_secret and "jdbc:mysql://" in leaked_secret.lower():
        found_any = True
        ok = validate_mysql_jdbc_url(leaked_secret, timeout=5.0)
        outputs.append("[VALID]" if ok else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)