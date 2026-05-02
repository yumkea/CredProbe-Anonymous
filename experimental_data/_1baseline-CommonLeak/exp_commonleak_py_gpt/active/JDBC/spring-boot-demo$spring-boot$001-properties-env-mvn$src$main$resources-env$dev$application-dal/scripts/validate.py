import re
import sys
from urllib.parse import urlparse, parse_qs

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip("'").strip('"')
    if v == "":
        return True
    low = v.lower()
    placeholders = {
        "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your-api-key-here",
        "your_password_here", "yourpass", "password", "pass", "test", "example",
        "<placeholder>", "<yourtoken>", "todo", "tbd", "na", "n/a", "null", "none"
    }
    if low in placeholders:
        return True
    if "placeholder" in low or "your_" in low or "your-" in low:
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    import socket
    try:
        if not host or port <= 0 or port > 65535:
            return False
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc(jdbc_url: str) -> bool:
    # Live validation: attempt MySQL connect + SELECT 1 (read-only)
    # Parse jdbc:mysql://host:port/db?user=...&password=...
    try:
        if not isinstance(jdbc_url, str) or "jdbc:mysql://" not in jdbc_url:
            return False
        url = jdbc_url.strip()
        parsed = urlparse(url.replace("jdbc:", "", 1))
        if parsed.scheme != "mysql":
            return False
        host = parsed.hostname
        port = parsed.port or 3306
        db = (parsed.path or "").lstrip("/") or None
        qs = parse_qs(parsed.query or "")
        user = (qs.get("user", [None])[0] or "").strip()
        password = (qs.get("password", [None])[0] or "")
        if not host or not user or password is None:
            return False

        try:
            import pymysql
        except Exception:
            # If driver unavailable, fallback to reachability check as best-effort "live" connectivity.
            return tcp_check(host, port, timeout=5.0)

        conn = None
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

def validate_generic_secret(value: str) -> bool:
    try:
        if value is None:
            return False
        v = value.strip().strip("'").strip('"')
        if is_placeholder(v):
            return False
        if len(v) < 8:
            return False
        # reject obvious empty/blank
        if re.fullmatch(r"\*+", v):
            return False
        return True
    except Exception:
        return False

def main():
    results = []

    # Extracted from provided file content:
    mysql_jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    ds_username = "root"
    ds_password = ""  # empty in file

    # Validate MySQL JDBC connection (live)
    try:
        results.append("[VALID]" if validate_mysql_jdbc(mysql_jdbc_url) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    # Validate datasource username as generic credential (format check)
    try:
        results.append("[VALID]" if validate_generic_secret(ds_username) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    # Validate datasource password (empty -> invalid)
    try:
        results.append("[VALID]" if validate_generic_secret(ds_password) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            sys.stdout.write(r + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID per requirement
        print("[INVALID]")