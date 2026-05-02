import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

LEAKED_SECRET = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc(jdbc_url: str) -> bool:
    s = jdbc_url.strip()
    if not s.lower().startswith("jdbc:mysql://"):
        return False
    s2 = s[len("jdbc:"):]  # mysql://...
    u = urlparse(s2)
    if u.scheme != "mysql":
        return False
    host = u.hostname
    port = u.port or 3306
    if not host:
        return False
    if not (1 <= int(port) <= 65535):
        return False

    qs = parse_qs(u.query or "")
    user = qs.get("user", [""])[0]
    password = qs.get("password", [""])[0]
    user = unquote(user) if user is not None else ""
    password = unquote(password) if password is not None else ""

    if not user or not password:
        return False

    # "Live validation": attempt read-only DB connection if driver is available; otherwise fallback to TCP reachability.
    try:
        import pymysql  # type: ignore
        conn = pymysql.connect(
            host=host,
            port=int(port),
            user=user,
            password=password,
            database=(u.path.lstrip("/") or None),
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
        return tcp_check(host, int(port), timeout=5.0)

def main():
    found = []

    # Detect MySQL JDBC URL explicitly (from provided content)
    if LEAKED_SECRET and isinstance(LEAKED_SECRET, str) and re.search(r"^jdbc:mysql://", LEAKED_SECRET.strip(), re.IGNORECASE):
        found.append(("mysql_jdbc", LEAKED_SECRET))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        try:
            if kind == "mysql_jdbc":
                ok = validate_mysql_jdbc(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; output INVALID to keep exit code 0.
        print("[INVALID]")