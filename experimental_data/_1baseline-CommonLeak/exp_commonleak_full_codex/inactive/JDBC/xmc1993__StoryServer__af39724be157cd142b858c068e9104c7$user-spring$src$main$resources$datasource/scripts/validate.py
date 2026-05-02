import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v):
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "xxxxx", "your_key_here", "your_api_key_here",
        "changeme", "change_me", "todo", "<placeholder>", "placeholder",
        "example", "test", "root", "password", "passwd", "123456", "admin"
    }
    return s in placeholders

def validate_mysql_conn(url, username, password, timeout=5):
    try:
        p = urlparse(url.replace("jdbc:", "", 1))
        host = p.hostname
        port = p.port or 3306
        db = (p.path or "").lstrip("/")
        q = parse_qs(p.query or "")
        user = username or (q.get("user", [None])[0])
        pwd = password or (q.get("password", [None])[0])

        if not host or not db or not user or not pwd:
            return False

        import pymysql
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=pwd,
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
            conn.close()
    except Exception:
        return False

def validate_generic_secret(value):
    if is_placeholder(value):
        return False
    return len(value.strip()) >= 8

def main():
    results = []

    jdbc_url = "jdbc:mysql://47.93.242.215:3306/story?useUnicode=true&characterEncoding=utf8"
    jdbc_username = "root"
    jdbc_password = "xmc117014"

    if jdbc_url and jdbc_username and jdbc_password:
        ok = validate_mysql_conn(jdbc_url, jdbc_username, jdbc_password, timeout=5)
        results.append("[VALID]" if ok else "[INVALID]")

    if jdbc_password:
        ok = validate_generic_secret(jdbc_password)
        results.append("[VALID]" if ok else "[INVALID]")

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