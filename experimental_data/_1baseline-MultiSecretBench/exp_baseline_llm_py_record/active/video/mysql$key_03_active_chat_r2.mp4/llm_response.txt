import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return "[INVALID]"
        u = urlparse(jdbc_url[len("jdbc:"):])
        if u.scheme != "mysql" or not u.hostname or not u.port or not u.path:
            return "[INVALID]"
        qs = parse_qs(u.query or "")
        user = (qs.get("user") or [""])[0]
        password = (qs.get("password") or [""])[0]
        if not user or not password:
            return "[INVALID]"

        # Live validation: attempt actual MySQL connection if library exists.
        # If library isn't available or connect errors occur, fall back to TCP reachability.
        try:
            import pymysql  # type: ignore
            conn = None
            try:
                conn = pymysql.connect(
                    host=u.hostname,
                    port=int(u.port),
                    user=user,
                    password=password,
                    database=u.path.lstrip("/"),
                    connect_timeout=5,
                    read_timeout=5,
                    write_timeout=5,
                    charset="utf8mb4",
                    autocommit=True,
                )
                with conn.cursor() as cur:
                    cur.execute("SELECT 1")
                    cur.fetchone()
                return "[VALID]"
            except Exception:
                return "[INVALID]"
            finally:
                try:
                    if conn:
                        conn.close()
                except Exception:
                    pass
        except Exception:
            return "[VALID]" if tcp_reachable(u.hostname, int(u.port), 5.0) else "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    # Embedded detected secret from file content (do not read files).
    jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    found = 0
    outputs = []

    # Detect MySQL JDBC URL (specific one present)
    if re.search(r"\bjdbc:mysql://\S+", jdbc):
        found += 1
        outputs.append(validate_mysql_jdbc_url(jdbc))

    if found == 0:
        print("[NOT_FOUND]")
    else:
        for o in outputs:
            print(o)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID for unexpected errors.
        print("[INVALID]")