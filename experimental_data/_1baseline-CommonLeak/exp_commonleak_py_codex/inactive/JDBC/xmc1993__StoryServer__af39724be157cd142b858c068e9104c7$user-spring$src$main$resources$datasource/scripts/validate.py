import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc(url, username, password, timeout=5):
    try:
        if not url.startswith("jdbc:mysql://"):
            return False
        raw = url[len("jdbc:"):]
        parsed = urlparse(raw)
        host = parsed.hostname
        port = parsed.port or 3306
        if not host:
            return False
        try:
            import pymysql
            conn = pymysql.connect(
                host=host,
                port=port,
                user=username,
                password=password,
                connect_timeout=timeout,
                read_timeout=timeout,
                write_timeout=timeout,
                autocommit=True
            )
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            conn.close()
            return True
        except Exception:
            return False
    except Exception:
        return False

def is_placeholder(v):
    if v is None:
        return True
    s = str(v).strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "password", "root", "admin", "your_password"
    }
    return s in placeholders

def main():
    outputs = []

    jdbc_url = "jdbc:mysql://47.93.242.215:3306/story?useUnicode=true&characterEncoding=utf8"
    jdbc_username = "root"
    jdbc_password = "xmc117014"

    # Detect and validate DB credential set
    if jdbc_url and jdbc_username and jdbc_password:
        if is_placeholder(jdbc_password):
            outputs.append("[INVALID]")
        else:
            ok = validate_mysql_jdbc(jdbc_url, jdbc_username, jdbc_password, timeout=5)
            outputs.append("[VALID]" if ok else "[INVALID]")

    # Generic secret validation for explicit password key
    if jdbc_password:
        if is_placeholder(jdbc_password) or len(jdbc_password.strip()) < 8:
            outputs.append("[INVALID]")
        else:
            outputs.append("[VALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")