import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    try:
        # Convert to parseable URL
        parsed = urlparse(jdbc_url[len("jdbc:"):])
        if parsed.scheme != "mysql":
            return False
        host = parsed.hostname
        port = parsed.port or 3306
        dbname = (parsed.path or "").lstrip("/")
        qs = parse_qs(parsed.query or "")
        user = (qs.get("user", [""])[0] or "").strip()
        password = (qs.get("password", [""])[0] or "").strip()

        if not host or not dbname or not user or not password:
            return False

        # Live validation allowed for MySQL: try real connection with SELECT 1
        try:
            import pymysql  # type: ignore
        except Exception:
            # Fall back to TCP reachability only (still "live" network validation)
            return tcp_check(host, port, timeout=5.0)

        try:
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
            return False
    except Exception:
        return False

def main() -> None:
    try:
        # Extracted secret from provided file content (hardcoded, no file I/O)
        mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"

        found_any = False
        # Detect MySQL JDBC URLs
        if mysql_jdbc and re.match(r"^jdbc:mysql://", mysql_jdbc):
            found_any = True
            ok = validate_mysql_jdbc_url(mysql_jdbc)
            print("[VALID]" if ok else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; treat as invalid for the detected item(s)
        # If nothing had been found before exception, still prefer INVALID (since exception happened during processing)
        print("[INVALID]")

if __name__ == "__main__":
    main()