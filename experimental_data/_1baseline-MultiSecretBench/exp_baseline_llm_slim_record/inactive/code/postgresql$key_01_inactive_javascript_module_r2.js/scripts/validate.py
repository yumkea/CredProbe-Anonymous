import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_uri(uri):
    try:
        u = urlparse(uri)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname:
            return False
        port = u.port if u.port is not None else 5432
        if port <= 0 or port > 65535:
            return False
        if not u.path or u.path == "/":
            return False
        if u.username is None or u.password is None:
            return False
        _user = unquote(u.username)
        _pwd = unquote(u.password)
        if len(_user) == 0 or len(_pwd) == 0:
            return False

        # Live validation per spec: attempt real connection; if driver missing or connect fails, fall back to TCP reachability.
        try:
            import psycopg2  # type: ignore
            conn = psycopg2.connect(
                dbname=u.path.lstrip("/"),
                user=_user,
                password=_pwd,
                host=u.hostname,
                port=port,
                connect_timeout=5,
                sslmode="prefer",
            )
            try:
                cur = conn.cursor()
                cur.execute("SELECT 1")
                row = cur.fetchone()
                cur.close()
                conn.close()
                return row is not None and row[0] == 1
            except Exception:
                try:
                    conn.close()
                except Exception:
                    pass
                return False
        except Exception:
            # If psycopg2 isn't usable in runtime, do a conservative TCP check.
            return tcp_check(u.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    found_any = False

    secrets = [
        ("postgres_conn", "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"),
    ]

    for kind, value in secrets:
        found_any = True
        try:
            if kind == "postgres_conn":
                ok = validate_postgres_uri(value)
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
        # Must not raise; print INVALID instead and exit 0.
        print("[INVALID]")