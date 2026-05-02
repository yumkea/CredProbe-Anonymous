import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc_url(jdbc_url, fallback_user=None, fallback_password=None, timeout=5):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        raw = jdbc_url[len("jdbc:mysql://"):]
        parsed = urlparse("mysql://" + raw)
        host = parsed.hostname
        port = parsed.port or 3306
        query = parse_qs(parsed.query or "")
        user = (query.get("user", [None])[0] or fallback_user)
        password = (query.get("password", [None])[0] or fallback_password)
        if not host or not user or password is None:
            return False
        try:
            import pymysql
            conn = pymysql.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                connect_timeout=timeout,
                read_timeout=timeout,
                write_timeout=timeout,
                autocommit=True,
                charset="utf8mb4",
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
    except Exception:
        return False

def is_non_placeholder_secret(value):
    if value is None:
        return False
    v = value.strip()
    if len(v) < 8:
        return False
    low = v.lower()
    placeholders = {
        "xxx", "xxxx", "changeme", "todo", "example", "test", "your_key_here",
        "<placeholder>", "password", "passwd", "secret", "apikey", "api_key"
    }
    if low in placeholders:
        return False
    if re.fullmatch(r"[xX*]+", v):
        return False
    return True

def main():
    findings = []

    jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    jdbc_username = "testuser"
    jdbc_password = "TestPass123!"

    # Detected DB credential/connection string
    db_valid = validate_mysql_jdbc_url(jdbc_url, fallback_user=jdbc_username, fallback_password=jdbc_password, timeout=5)
    findings.append("[VALID]" if db_valid else "[INVALID]")

    # Detected generic secret: jdbc.password
    findings.append("[VALID]" if is_non_placeholder_secret(jdbc_password) else "[INVALID]")

    if findings:
        for line in findings:
            print(line)
    else:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")