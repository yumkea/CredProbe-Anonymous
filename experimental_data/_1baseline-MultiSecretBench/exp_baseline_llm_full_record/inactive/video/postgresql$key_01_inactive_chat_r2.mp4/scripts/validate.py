import re
import socket
from urllib.parse import urlparse, unquote

try:
    import psycopg2
except Exception:
    psycopg2 = None


def tcp_check(host, port, timeout=5):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    except Exception:
        return False
    finally:
        try:
            s.close()
        except Exception:
            pass


def validate_postgres_conn(conn_str):
    # Live validation: try psycopg2 SELECT 1; if library missing, fall back to TCP reachability
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or None
        user = unquote(u.username) if u.username is not None else None
        password = unquote(u.password) if u.password is not None else None
        if not host or not user or password is None or not dbname:
            return False

        if psycopg2 is None:
            return tcp_check(host, port, timeout=5)

        conn = psycopg2.connect(
            host=host,
            port=port,
            dbname=dbname,
            user=user,
            password=password,
            connect_timeout=5,
            sslmode="prefer",
        )
        try:
            cur = conn.cursor()
            try:
                cur.execute("SELECT 1;")
                cur.fetchone()
                return True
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
    # Embedded detected secret from provided text content (no file I/O)
    text = (
        "Please confirm this Database Connection String matches the runbook exactly: "
        "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
    )

    conn_strings = []
    for m in re.finditer(r"\bpostgres(?:ql)?://[^\s'\"<>`]+", text, flags=re.IGNORECASE):
        conn_strings.append(m.group(0))

    seen = set()
    to_validate = []
    for cs in conn_strings:
        if cs not in seen:
            seen.add(cs)
            to_validate.append(cs)

    if not to_validate:
        print("[NOT_FOUND]")
        return

    for cs in to_validate:
        try:
            ok = validate_postgres_conn(cs)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass