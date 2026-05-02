import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc(jdbc_url, username, password):
    try:
        m = re.match(r"^jdbc:mysql://", jdbc_url.strip(), re.IGNORECASE)
        if not m:
            return False

        u = jdbc_url.strip()[len("jdbc:"):]
        parsed = urlparse(u)
        host = parsed.hostname
        port = parsed.port or 3306

        if not host:
            return False

        if not tcp_check(host, port, timeout=5):
            return False

        try:
            import pymysql
        except Exception:
            return False

        qs = parse_qs(parsed.query or "")
        db = (parsed.path or "").lstrip("/") or None
        user_in_url = qs.get("user", [None])[0]
        pass_in_url = qs.get("password", [None])[0]

        user = username if username else user_in_url
        pwd = password if password else pass_in_url

        if not user or not pwd:
            return False

        conn = None
        try:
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
    results = []

    jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    username = "fpuser"
    password = "510"

    found_any = False
    if jdbc_url and "jdbc:mysql://" in jdbc_url.lower():
        found_any = True
        ok = validate_mysql_jdbc(jdbc_url, username, password)
        results.append("[VALID]" if ok else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for r in results:
        print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")