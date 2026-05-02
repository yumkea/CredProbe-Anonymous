import re
import socket
from urllib.parse import urlparse, unquote

try:
    import psycopg2
except Exception:
    psycopg2 = None


LEAKED = [
    "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb",
]

TIMEOUT_SOCK = 5
TIMEOUT_DB = 5


def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_", "xxx", "xxxx", "todo", "tbd",
        "<placeholder>", "placeholder", "example", "test", "sample",
        "replace_me", "replaceme", "dummy",
    ]
    return any(p in v for p in placeholders)


def tcp_reachable(host: str, port: int, timeout: int = TIMEOUT_SOCK) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def validate_postgres_conn_str(conn: str) -> bool:
    if not isinstance(conn, str) or not conn:
        return False
    if not re.match(r"^postgres(?:ql)?://", conn):
        return False
    try:
        u = urlparse(conn)
        if u.scheme not in ("postgres", "postgresql"):
            return False
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or None
        user = unquote(u.username) if u.username is not None else None
        password = unquote(u.password) if u.password is not None else None
        if not host or not user or password is None or not dbname:
            return False
        if is_placeholder(user) or is_placeholder(password) or is_placeholder(dbname):
            return False

        if psycopg2 is None:
            return tcp_reachable(host, int(port), TIMEOUT_SOCK)

        try:
            conn_obj = psycopg2.connect(
                dbname=dbname,
                user=user,
                password=password,
                host=host,
                port=int(port),
                connect_timeout=TIMEOUT_DB,
                sslmode="prefer",
            )
            try:
                conn_obj.autocommit = True
                cur = conn_obj.cursor()
                try:
                    cur.execute("SELECT 1")
                    _ = cur.fetchone()
                    return True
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
    except Exception:
        return False


def main():
    found_any = False
    for s in LEAKED:
        found_any = True
        try:
            ok = validate_postgres_conn_str(s)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")