import re, sys, socket
from urllib.parse import urlparse, parse_qs, unquote

def tcp_check(host, port, timeout=5):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    except Exception:
        return False
    finally:
        try:
            s.close()
        except Exception:
            pass

def mysql_live_check_jdbc(jdbc_url, timeout=5):
    try:
        import pymysql
    except Exception:
        return False, "no_driver"

    try:
        if not jdbc_url.lower().startswith("jdbc:mysql://"):
            return False, "bad_scheme"
        url = jdbc_url[len("jdbc:"):]
        u = urlparse(url)
        host = u.hostname
        port = u.port or 3306
        db = (u.path or "").lstrip("/") or None
        q = parse_qs(u.query)
        user = q.get("user", [None])[0]
        password = q.get("password", [None])[0]
        if host is None or user is None or password is None or db is None:
            return False, "missing_parts"
        user = unquote(user)
        password = unquote(password)

        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=db,
            connect_timeout=timeout,
            read_timeout=timeout,
            write_timeout=timeout,
            charset="utf8mb4",
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True, "ok"
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False, "connect_failed"

def main():
    outputs = []

    # Extracted from provided file content
    jdbc_mysql = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"

    # Validate as database credential (MySQL JDBC URL) with live auth
    try:
        ok, _reason = mysql_live_check_jdbc(jdbc_mysql, timeout=5)
        outputs.append("[VALID]" if ok else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; do not print [ERROR]
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)