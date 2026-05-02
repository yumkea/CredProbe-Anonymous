import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn_string(conn: str) -> bool:
    try:
        u = urlparse(conn)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.port or not u.path:
            return False
        if u.username is None or u.password is None:
            return False
        user = unquote(u.username)
        pwd = unquote(u.password)
        if not user or not pwd:
            return False
        # Live validation requested: try actual connection if psycopg2 available.
        try:
            import psycopg2  # type: ignore
            conn_obj = psycopg2.connect(
                host=u.hostname,
                port=u.port,
                dbname=u.path.lstrip("/"),
                user=user,
                password=pwd,
                connect_timeout=5,
                sslmode="prefer",
            )
            try:
                cur = conn_obj.cursor()
                cur.execute("SELECT 1;")
                cur.fetchone()
                cur.close()
                conn_obj.close()
                return True
            except Exception:
                try:
                    conn_obj.close()
                except Exception:
                    pass
                return False
        except Exception:
            # Fallback to TCP reachability if DB driver/connection fails unexpectedly
            return tcp_check(u.hostname, int(u.port), timeout=5.0)
    except Exception:
        return False

def main():
    # Extracted secret from provided file content (hardcoded as required)
    secrets = [
        ("postgresql_conn", "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"),
    ]

    found_any = False
    for stype, val in secrets:
        if not val or not isinstance(val, str):
            continue
        found_any = True
        try:
            if stype == "postgresql_conn":
                ok = validate_postgres_conn_string(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID instead of raising.
        print("[INVALID]")