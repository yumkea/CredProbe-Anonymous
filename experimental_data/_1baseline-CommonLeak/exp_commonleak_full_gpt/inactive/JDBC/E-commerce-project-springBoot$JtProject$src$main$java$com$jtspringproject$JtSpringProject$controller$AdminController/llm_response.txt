import re
import socket
from urllib.parse import urlparse, parse_qs

import pymysql


def validate_mysql_jdbc(jdbc_url: str, user_arg: str, pass_arg: str, timeout: int = 5) -> bool:
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    u = urlparse(jdbc_url[len("jdbc:"):])
    host = u.hostname
    port = u.port or 3306
    db = (u.path or "").lstrip("/") or None
    q = parse_qs(u.query or "")
    user = q.get("user", [user_arg])[0]
    password = q.get("password", [pass_arg])[0]

    # Live validation: real DB connect + SELECT 1
    conn = pymysql.connect(
        host=host,
        port=port,
        user=user,
        password=password,
        database=db,
        connect_timeout=timeout,
        read_timeout=timeout,
        write_timeout=timeout,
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


def main():
    found_any = False

    # Extracted from file:
    # DriverManager.getConnection("jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!","root","")
    jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    user = "root"
    password = ""

    # Validate DB credential (live)
    found_any = True
    try:
        ok = validate_mysql_jdbc(jdbc, user, password, timeout=5)
        print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; do not print [ERROR]
        print("[INVALID]")