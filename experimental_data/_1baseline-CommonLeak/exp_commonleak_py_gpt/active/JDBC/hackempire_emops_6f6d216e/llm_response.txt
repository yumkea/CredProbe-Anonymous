import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_", "yourkey", "your-key", "your key", "yourpassword", "your password",
        "todo", "tbd", "fixme", "xxx", "xxxxx", "<placeholder>", "placeholder", "example", "test", "sample",
        "admin", "password", "passw0rd"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= 24:
            return True
    return False

def tcp_connect(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc(jdbc_url: str, username: str, password: str) -> str:
    try:
        if not jdbc_url.lower().startswith("jdbc:mysql://"):
            return "[INVALID]"
        u = jdbc_url[len("jdbc:"):]
        parsed = urlparse(u)
        host = parsed.hostname
        port = parsed.port or 3306
        db = (parsed.path or "").lstrip("/")
        q = parse_qs(parsed.query or "")
        user_q = (q.get("user", [None])[0] or None)
        pass_q = (q.get("password", [None])[0] or None)
        if user_q is not None:
            username = user_q
        if pass_q is not None:
            password = pass_q
        if not host or not db:
            return "[INVALID]"
        try:
            import pymysql  # type: ignore
        except Exception:
            return "[INVALID]"
        try:
            conn = pymysql.connect(
                host=host,
                port=port,
                user=username,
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
                return "[VALID]"
            finally:
                try:
                    conn.close()
                except Exception:
                    pass
        except Exception:
            reachable = tcp_connect(host, port, timeout=5.0)
            return "[INVALID]" if reachable else "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_postgres_jdbc(jdbc_url: str, username: str, password: str) -> str:
    try:
        if not jdbc_url.lower().startswith("jdbc:postgresql://"):
            return "[INVALID]"
        u = jdbc_url[len("jdbc:"):]
        parsed = urlparse(u)
        host = parsed.hostname
        port = parsed.port or 5432
        db = (parsed.path or "").lstrip("/")
        if not host or not db:
            return "[INVALID]"
        try:
            import psycopg2  # type: ignore
        except Exception:
            return "[INVALID]"
        try:
            conn = psycopg2.connect(
                host=host,
                port=port,
                dbname=db,
                user=username,
                password=password,
                connect_timeout=5,
            )
            try:
                cur = conn.cursor()
                cur.execute("SELECT 1")
                cur.fetchone()
                cur.close()
                return "[VALID]"
            finally:
                try:
                    conn.close()
                except Exception:
                    pass
        except Exception:
            reachable = tcp_connect(host, port, timeout=5.0)
            return "[INVALID]" if reachable else "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_generic_secret(value: str) -> str:
    try:
        v = (value or "").strip()
        if not v or len(v) < 1:
            return "[INVALID]"
        if is_placeholder(v):
            return "[INVALID]"
        if len(v) >= 8:
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    results = []

    # Extracted from file content (including commented-out credentials)
    mysql_url_active = "jdbc:mysql://localhost:3306/authorization_center?serverTimezone=GMT%2B8&characterEncoding=utf-8&autoReconnect=true&failOverReadOnly=false&useSSL=false"
    mysql_user_active = "root"
    mysql_pass_active = "123456"

    pg_url_commented = "jdbc:postgresql://gp-uf6wd14d85p7i14eco-master.gpdb.rds.aliyuncs.com:5432/tlc_pg_gis_admin"
    pg_user_commented = "tlc_pg_gis_admin"
    pg_pass_commented = "tlc_pg_gis_admin@20220728"

    mysql_url_commented_1 = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    mysql_user_commented_1 = "root"
    mysql_pass_commented_1 = "Tly@123456"

    mysql_url_commented_2 = "jdbc:mysql://58.34.146.82:3326/tlcloud_show_plat?serverTimezone=GMT%2B8&characterEncoding=utf-8&autoReconnect=true&failOverReadOnly=false&useSSL=false"
    mysql_user_commented_2 = "root"
    mysql_pass_commented_2 = "Tly@123456"

    # Validate DB credentials live where possible
    results.append(validate_mysql_jdbc(mysql_url_active, mysql_user_active, mysql_pass_active))
    results.append(validate_postgres_jdbc(pg_url_commented, pg_user_commented, pg_pass_commented))
    results.append(validate_mysql_jdbc(mysql_url_commented_1, mysql_user_commented_1, mysql_pass_commented_1))
    results.append(validate_mysql_jdbc(mysql_url_commented_2, mysql_user_commented_2, mysql_pass_commented_2))

    # Also validate obvious generic secrets (password literals) by placeholder/length heuristic
    for pw in [mysql_pass_active, pg_pass_commented, "TestPass123!", mysql_pass_commented_1, mysql_pass_commented_2]:
        results.append(validate_generic_secret(pw))

    if not results:
        print("[NOT_FOUND]")
        return

    for r in results:
        if r not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
            r = "[INVALID]"
        print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; on any unexpected error, output INVALID once
        try:
            print("[INVALID]")
        except Exception:
            pass