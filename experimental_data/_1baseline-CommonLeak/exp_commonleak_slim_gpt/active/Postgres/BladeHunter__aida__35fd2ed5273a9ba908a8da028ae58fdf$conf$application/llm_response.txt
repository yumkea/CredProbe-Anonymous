import re
import base64
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_", "replace", "placeholder", "<placeholder>",
        "example", "test", "todo", "xxx", "xxxx", "password", "secret", "token", "key"
    ]
    return any(p in v for p in placeholders)

def validate_generic_secret(value: str) -> bool:
    v = (value or "").strip()
    if len(v) < 8:
        return False
    if is_placeholder(v):
        return False
    return True

def validate_postgres_conn(conn: str, timeout: float = 5.0) -> bool:
    try:
        import psycopg2
        u = urlparse(conn)
        if u.scheme not in ("postgres", "postgresql"):
            return False
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or None
        user = u.username
        password = u.password
        if not (host and dbname and user is not None and password is not None):
            return False
        kwargs = dict(
            host=host,
            port=port,
            dbname=dbname,
            user=user,
            password=password,
            connect_timeout=int(max(1, min(10, timeout))),
            sslmode="prefer",
        )
        conn_obj = psycopg2.connect(**kwargs)
        try:
            conn_obj.set_session(readonly=True, autocommit=True)
            cur = conn_obj.cursor()
            try:
                cur.execute("SELECT 1")
                row = cur.fetchone()
                return bool(row and row[0] == 1)
            finally:
                try:
                    cur.close()
                except Exception:
                    pass
        finally:
            try:
                conn_obj.close()
            except Exception:
                pass
    except Exception:
        return False

def validate_mongo_seed(seed: str, timeout: float = 3.0) -> bool:
    try:
        host, port_s = seed.rsplit(":", 1)
        port = int(port_s)
        if not host or port <= 0 or port > 65535:
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            s.settimeout(timeout)
            s.connect((host, port))
            return True
        finally:
            try:
                s.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    found = []

    app_secret = "dCGrDCy3BVAUPyBfI067XRLdVYxk42MeXY2TToo8vEbe0GV2SQvSzKGWOOo4JHdL"
    found.append(("generic_secret", app_secret))

    pg_conn = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
    found.append(("postgres_conn", pg_conn))

    mongo_seed = "127.0.0.1:27017"
    found.append(("mongo_seed", mongo_seed))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        try:
            if kind == "postgres_conn":
                ok = validate_postgres_conn(val, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
            elif kind == "mongo_seed":
                ok = validate_mongo_seed(val, timeout=3.0)
                print("[VALID]" if ok else "[INVALID]")
            elif kind == "generic_secret":
                ok = validate_generic_secret(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; emit INVALID rather than raising.
        print("[INVALID]")