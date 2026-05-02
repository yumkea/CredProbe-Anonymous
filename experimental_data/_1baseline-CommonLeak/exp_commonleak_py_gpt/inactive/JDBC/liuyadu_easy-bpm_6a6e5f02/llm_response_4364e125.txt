import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc(jdbc_url, timeout=5):
    try:
        if not jdbc_url.lower().startswith("jdbc:mysql://"):
            return False

        u = jdbc_url[len("jdbc:"):]
        parsed = urlparse(u)
        if not parsed.hostname:
            return False
        port = parsed.port or 3306

        qs = parse_qs(parsed.query or "")
        user = (qs.get("user", [""]) or [""])[0]
        password = (qs.get("password", [""]) or [""])[0]
        if not user or not password:
            return False

        try:
            import pymysql
        except Exception:
            # Fall back to reachability only if driver unavailable
            return tcp_check(parsed.hostname, port, timeout=timeout)

        conn = None
        try:
            conn = pymysql.connect(
                host=parsed.hostname,
                port=port,
                user=user,
                password=password,
                database=(parsed.path or "").lstrip("/") or None,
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

def validate_generic_secret(value):
    try:
        v = (value or "").strip()
        if len(v) < 1:
            return False
        low = v.lower()
        placeholders = [
            "changeme", "change_me", "your", "your_key", "yourkey", "your_password",
            "yourpass", "your-pass", "your_secret", "yoursecret", "todo",
            "<placeholder>", "placeholder", "example", "test", "xxx", "xxxx", "12345678"
        ]
        if any(p in low for p in placeholders):
            return False
        if v in {"123456", "password", "admin", "root"}:
            return False
        return len(v) >= 8
    except Exception:
        return False

def main():
    findings = []

    mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    user = "root"
    password = "123456"

    findings.append(("mysql_jdbc", mysql_jdbc))
    findings.append(("db_user", user))
    findings.append(("db_password", password))

    outputs = []

    # Validate MySQL JDBC with live connection attempt (or TCP reachability fallback)
    try:
        outputs.append("[VALID]" if validate_mysql_jdbc(mysql_jdbc) else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    # Generic secret checks for USER/PASSWORD strings (format/placeholder logic)
    try:
        outputs.append("[VALID]" if validate_generic_secret(user) else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    try:
        outputs.append("[VALID]" if validate_generic_secret(password) else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID on unexpected runtime issues
        print("[INVALID]")