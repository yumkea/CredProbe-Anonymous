import re
import sys
import base64
import json
import socket
from urllib.parse import urlparse, parse_qs

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "xxx", "xxxxx", "example", "sample", "<placeholder>", "placeholder",
        "test", "password", "pass", "secret", "token", "key"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_mysql_jdbc(url: str, timeout=5) -> bool:
    # Live validation per spec: use pymysql, execute SELECT 1
    try:
        import pymysql
    except Exception:
        return False

    try:
        # Accept jdbc:mysql://host:port/db?user=...&password=...
        if not url.lower().startswith("jdbc:mysql://"):
            return False
        u = url[len("jdbc:"):]  # mysql://...
        parsed = urlparse(u)
        if parsed.scheme.lower() != "mysql":
            return False
        host = parsed.hostname
        port = parsed.port or 3306
        db = (parsed.path or "").lstrip("/")
        qs = parse_qs(parsed.query or "")
        user = (qs.get("user") or [""])[0]
        password = (qs.get("password") or [""])[0]

        if not host or not db or not user:
            return False
        if password == "" or is_placeholder(password):
            return False

        conn = None
        try:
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
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True
        finally:
            try:
                if conn:
                    conn.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    labels = []

    # Embedded extracted value(s) from provided file content
    mysql_jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"

    # Detect and validate MySQL JDBC URL
    if mysql_jdbc_url and mysql_jdbc_url.lower().startswith("jdbc:mysql://"):
        try:
            ok = validate_mysql_jdbc(mysql_jdbc_url, timeout=5)
            labels.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            labels.append("[INVALID]")

    if not labels:
        safe_print("[NOT_FOUND]")
    else:
        for l in labels:
            safe_print(l)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID on unexpected errors
        safe_print("[INVALID]")