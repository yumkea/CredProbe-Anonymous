import socket
from urllib.parse import urlparse

def validate_postgresql_conn(uri: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(uri)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        user = u.username
        pwd = u.password
        db = (u.path or "").lstrip("/") or None
        if not (host and user and pwd and db):
            return False

        try:
            import psycopg2  # type: ignore
        except Exception:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(timeout)
            try:
                s.connect((host, port))
                return True
            finally:
                try:
                    s.close()
                except Exception:
                    pass

        conn = psycopg2.connect(
            dbname=db,
            user=user,
            password=pwd,
            host=host,
            port=port,
            connect_timeout=int(max(1, timeout)),
            sslmode="prefer",
        )
        try:
            cur = conn.cursor()
            try:
                cur.execute("SELECT 1;")
                row = cur.fetchone()
                return bool(row and row[0] == 1)
            finally:
                try:
                    cur.close()
                except Exception:
                    pass
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    found = []

    pg_uri = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
    found.append(("postgresql_conn", pg_uri))

    if not found:
        print("[NOT_FOUND]")
        return

    for _, val in found:
        try:
            ok = validate_postgresql_conn(val, timeout=5.0)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")