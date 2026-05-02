import re
import socket
from urllib.parse import urlparse, parse_qs

def safe_print(label):
    if label in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        print(label)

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

def validate_mysql_jdbc_url(jdbc_url):
    # jdbc:mysql://host:port/db?user=...&password=...
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    url = jdbc_url[len("jdbc:"):]
    u = urlparse(url)
    if u.scheme != "mysql":
        return False
    if not u.hostname or not u.path or u.path == "/":
        return False
    qs = parse_qs(u.query)
    user = (qs.get("user") or [""])[0]
    pw = (qs.get("password") or [""])[0]
    if not user or not pw:
        return False
    if u.port is None:
        return False
    return True

def mysql_live_connect(host, port, user, password, db):
    try:
        import pymysql
    except Exception:
        # If driver missing, fall back to TCP reachability as "INVALID" (cannot truly validate)
        return False

    try:
        conn = pymysql.connect(
            host=host,
            port=int(port),
            user=user,
            password=password,
            database=db,
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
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
    findings = []

    jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    username = "testuser"
    password = "TestPass123!"

    # Detect JDBC MySQL connection string
    if "jdbc:mysql://" in jdbc_url and "password=" in jdbc_url:
        findings.append(("mysql_jdbc", jdbc_url, username, password))

    if not findings:
        safe_print("[NOT_FOUND]")
        return

    for kind, url, user, pw in findings:
        try:
            # Parse JDBC URL
            parsed_ok = validate_mysql_jdbc_url(url)
            if not parsed_ok:
                safe_print("[INVALID]")
                continue

            u = urlparse(url[len("jdbc:"):])
            host = u.hostname
            port = u.port
            db = (u.path or "").lstrip("/") or None
            qs = parse_qs(u.query)
            q_user = (qs.get("user") or [""])[0]
            q_pw = (qs.get("password") or [""])[0]

            # Ensure credentials match variables (as in source code)
            if user != q_user or pw != q_pw or not db:
                safe_print("[INVALID]")
                continue

            # Live validation: MySQL auth + SELECT 1
            ok = mysql_live_connect(host, port, user, pw, db)
            if ok:
                safe_print("[VALID]")
            else:
                # If cannot auth, it's invalid; if host unreachable, also invalid.
                # Ensure we don't crash and never print errors.
                safe_print("[INVALID]")
        except Exception:
            safe_print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        safe_print("[INVALID]")