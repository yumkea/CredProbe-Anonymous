import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc(jdbc_url, user, password, timeout=5):
    try:
        # Prefer a real DB auth validation if possible
        try:
            import pymysql  # type: ignore
        except Exception:
            pymysql = None

        # Parse jdbc:mysql://host:port/db?user=...&password=...
        m = re.match(r'^\s*jdbc:mysql://([^/]+)/([^?]+)(\?.*)?\s*$', jdbc_url)
        if not m:
            return False

        hostport = m.group(1)
        dbname = m.group(2)
        query = m.group(3)[1:] if m.group(3) and m.group(3).startswith("?") else ""

        if ":" in hostport:
            host, port_s = hostport.rsplit(":", 1)
            try:
                port = int(port_s)
            except Exception:
                port = 3306
        else:
            host, port = hostport, 3306

        q = parse_qs(query, keep_blank_values=True)
        q_user = q.get("user", [None])[0]
        q_pass = q.get("password", [None])[0]
        if q_user is not None:
            user = unquote(q_user)
        if q_pass is not None:
            password = unquote(q_pass)

        if pymysql is None:
            # Cannot perform auth; use connectivity as best-effort check
            return tcp_check(host, port, timeout=timeout)

        conn = None
        try:
            conn = pymysql.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                database=dbname,
                connect_timeout=timeout,
                read_timeout=timeout,
                write_timeout=timeout,
                autocommit=True,
                charset="utf8mb4",
            )
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True
        finally:
            try:
                if conn is not None:
                    conn.close()
            except Exception:
                pass
    except Exception:
        return False

def is_placeholder(s):
    if s is None:
        return True
    v = s.strip().lower()
    if not v:
        return True
    placeholders = {
        "x", "xx", "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your-api-key",
        "yourapikey", "your_api_key", "your_token_here", "token", "password", "pass", "pwd",
        "secret", "apikey", "api_key", "<placeholder>", "placeholder", "todo", "test", "example",
        "null", "none"
    }
    if v in placeholders:
        return True
    if re.fullmatch(r"[x\*]+", v):
        return True
    if "your_" in v or "replace" in v:
        return True
    return False

def main():
    found_any = False

    # Extracted from file content (hardcoded)
    DB_URL = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    USER = "testuser"
    PASSWORD = "TestPass123!"

    # Validate DB URL contains credentials and validate via live connection
    if DB_URL and USER and PASSWORD:
        found_any = True
        if is_placeholder(USER) or is_placeholder(PASSWORD) or len(PASSWORD.strip()) < 8:
            print("[INVALID]")
        else:
            ok = validate_mysql_jdbc(DB_URL, USER, PASSWORD, timeout=5)
            print("[VALID]" if ok else "[INVALID]")

    # Also treat explicit PASSWORD as a generic secret; validate as non-placeholder and length>=8
    if PASSWORD:
        found_any = True
        if is_placeholder(PASSWORD) or len(PASSWORD.strip()) < 8:
            print("[INVALID]")
        else:
            print("[VALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for any unexpected error
        try:
            print("[INVALID]")
        except Exception:
            pass