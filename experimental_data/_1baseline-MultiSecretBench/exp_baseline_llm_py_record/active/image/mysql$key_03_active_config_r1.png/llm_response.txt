import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def is_placeholder(s):
    if s is None:
        return True
    v = s.strip().strip('"').strip("'").lower()
    placeholders = {
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo", "tbd",
        "example", "sample", "test", "xxx", "xxxxx", "<placeholder>", "password", "pass"
    }
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    if v.startswith("example_") or v.endswith("_example"):
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not isinstance(jdbc_url, str) or not jdbc_url.strip():
            return False
        s = jdbc_url.strip().strip('"').strip("'")
        if not s.lower().startswith("jdbc:mysql://"):
            return False
        # Convert to parseable URL
        u = s[len("jdbc:"):]  # mysql://...
        parsed = urlparse(u)
        if parsed.scheme != "mysql":
            return False
        host = parsed.hostname
        port = parsed.port or 3306
        dbname = (parsed.path or "").lstrip("/")
        q = parse_qs(parsed.query or "")
        user = (q.get("user", [None])[0] or "")
        password = (q.get("password", [None])[0] or "")
        if not host or not dbname:
            return False
        if not user or not password:
            return False
        if is_placeholder(user) or is_placeholder(password):
            return False
        # Live validation per spec: TCP port connectivity check is not sufficient for MySQL,
        # but actual auth requires pymysql. We'll attempt real connection & SELECT 1.
        try:
            import pymysql
            conn = pymysql.connect(
                host=host,
                port=int(port),
                user=user,
                password=password,
                database=dbname,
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
            # If DB driver fails or auth fails, treat as invalid (do not crash)
            # As a fallback, only if the port is not reachable, definitely invalid.
            if not tcp_check(host, int(port), timeout=5):
                return False
            return False
    except Exception:
        return False

def main():
    leaked_secret = 'jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!'
    findings = []

    # Detect MySQL JDBC URL
    if re.search(r'jdbc:mysql://', leaked_secret, re.IGNORECASE):
        findings.append(("mysql_jdbc", leaked_secret))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        ok = False
        try:
            if kind == "mysql_jdbc":
                ok = validate_mysql_jdbc_url(value)
            else:
                ok = False
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for any unexpected error
        print("[INVALID]")