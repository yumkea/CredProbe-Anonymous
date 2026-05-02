import re
import sys
import socket
from urllib.parse import urlparse, parse_qs, unquote

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-password", "your_password",
        "yourpass", "your_pass", "password", "passwd", "pwd", "secret", "token", "apikey",
        "api_key", "example", "test", "todo", "xxx", "xxxx", "<placeholder>", "placeholder",
        "root"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "change" in v or "placeholder" in v:
        return True
    return False

def parse_mysql_jdbc_url(jdbc_url: str):
    s = jdbc_url.strip()
    if not s.lower().startswith("jdbc:mysql://"):
        return None
    # Convert to parseable URL by stripping jdbc:
    url = s[len("jdbc:"):]
    u = urlparse(url)
    host = u.hostname
    port = u.port or 3306
    db = (u.path or "").lstrip("/") if u.path else ""
    qs = parse_qs(u.query or "", keep_blank_values=True)
    user = qs.get("user", [None])[0]
    password = qs.get("password", [None])[0]
    if user is not None:
        user = unquote(user)
    if password is not None:
        password = unquote(password)
    return {
        "host": host,
        "port": port,
        "db": db,
        "user": user,
        "password": password,
    }

def validate_mysql_connect(host, port, user, password, db):
    try:
        import pymysql
    except Exception:
        return False
    try:
        conn = pymysql.connect(
            host=host,
            port=int(port),
            user=user,
            password=password,
            database=db if db else None,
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
        finally:
            conn.close()
        return True
    except Exception:
        return False

def validate_tcp_reachable(host, port):
    try:
        with socket.create_connection((host, int(port)), timeout=5):
            return True
    except Exception:
        return False

def main():
    # Embedded values extracted from the provided file content (no file I/O).
    jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    jdbc_password = "TestPass123!"
    jdbc_username = "testuser"

    findings = []

    # Detect MySQL JDBC connection string
    if jdbc_url and isinstance(jdbc_url, str):
        info = parse_mysql_jdbc_url(jdbc_url)
        if info and info.get("host") and info.get("port"):
            findings.append(("mysql_jdbc", info))

    # Detect generic secret (jdbc.password)
    if jdbc_password and isinstance(jdbc_password, str):
        findings.append(("generic_password", jdbc_password))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, item in findings:
        try:
            if kind == "mysql_jdbc":
                host = item.get("host")
                port = item.get("port")
                db = item.get("db")
                user = item.get("user") or jdbc_username
                password = item.get("password") or jdbc_password

                if not host or not port or not user or password is None:
                    print("[INVALID]")
                    continue

                if is_placeholder(user) or is_placeholder(password):
                    print("[INVALID]")
                    continue

                # Live validation: actual DB connect + SELECT 1; if driver unavailable, fallback to TCP reachability
                ok = validate_mysql_connect(host, port, user, password, db)
                if ok:
                    print("[VALID]")
                else:
                    # If cannot auth/connect, try reachability as weak signal; but per spec, DB should actually connect.
                    # If only reachable but auth failed, mark INVALID.
                    _ = validate_tcp_reachable(host, port)
                    print("[INVALID]")

            elif kind == "generic_password":
                val = item
                if is_placeholder(val) or len(val.strip()) < 8:
                    print("[INVALID]")
                else:
                    # Format check only for generic secret
                    print("[VALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; pipeline will mark exceptions as [ERROR], so keep exit code 0.
        print("[INVALID]")
        sys.exit(0)