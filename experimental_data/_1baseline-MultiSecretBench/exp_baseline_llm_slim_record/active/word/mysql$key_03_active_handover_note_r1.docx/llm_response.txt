import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url):
    # Format: jdbc:mysql://host:port/db?user=...&password=...
    if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
        return False
    try:
        u = urlparse(jdbc_url[len("jdbc:"):])  # strip jdbc:
        if u.scheme != "mysql":
            return False
        if not u.hostname or not u.port or not u.path or u.path == "/":
            return False
        qs = parse_qs(u.query)
        user = (qs.get("user") or [""])[0]
        pwd = (qs.get("password") or [""])[0]
        if not user or not pwd:
            return False
        if len(pwd) < 3:
            return False
        return True
    except Exception:
        return False

def validate_mysql_connect(host, port, db, user, password, timeout=5):
    try:
        import pymysql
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

    jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    # Extract and validate
    if jdbc and "jdbc:mysql://" in jdbc:
        found_any = True
        try:
            if not validate_mysql_jdbc_url(jdbc):
                print("[INVALID]")
            else:
                u = urlparse(jdbc[len("jdbc:"):])
                host = u.hostname
                port = u.port or 3306
                db = (u.path or "").lstrip("/")
                qs = parse_qs(u.query)
                user = (qs.get("user") or [""])[0]
                pwd = (qs.get("password") or [""])[0]

                # Live validation: try actual MySQL login; if library/connect fails, fallback to TCP reachability.
                ok = False
                try:
                    ok = validate_mysql_connect(host, port, db, user, pwd, timeout=5)
                except Exception:
                    ok = False

                if ok:
                    print("[VALID]")
                else:
                    # Fallback per constraints: if cannot authenticate, still check reachability to distinguish obvious dead endpoints
                    if tcp_check(host, port, timeout=5):
                        print("[INVALID]")
                    else:
                        print("[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; emit INVALID rather than raising.
        print("[INVALID]")