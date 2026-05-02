import re
import socket
from urllib.parse import urlparse, unquote

try:
    import psycopg2  # type: ignore
except Exception:
    psycopg2 = None


LEAKED_SECRET = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"


def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    s = None
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        return True
    except Exception:
        return False
    finally:
        try:
            if s:
                s.close()
        except Exception:
            pass


def validate_postgres_conn_str(conn_str: str) -> bool:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.port or not u.path or u.path == "/":
            return False
        if u.username is None or u.password is None:
            return False
        return True
    except Exception:
        return False


def try_psycopg2_connect(conn_str: str) -> bool:
    if psycopg2 is None:
        return False
    conn = None
    cur = None
    try:
        conn = psycopg2.connect(conn_str, connect_timeout=5)
        conn.set_session(readonly=True, autocommit=True)
        cur = conn.cursor()
        cur.execute("SELECT 1;")
        row = cur.fetchone()
        return row is not None and row[0] == 1
    except Exception:
        return False
    finally:
        try:
            if cur:
                cur.close()
        except Exception:
            pass
        try:
            if conn:
                conn.close()
        except Exception:
            pass


def main() -> None:
    findings = []

    # Extract and de-duplicate Postgres URL(s) embedded in the provided text content
    # (Hardcoded here as the known leaked secret from the file)
    candidates = [LEAKED_SECRET]

    seen = set()
    for c in candidates:
        if c in seen:
            continue
        seen.add(c)

        if not validate_postgres_conn_str(c):
            findings.append(False)
            continue

        u = urlparse(c)
        host = u.hostname
        port = int(u.port) if u.port else 5432

        # If the port isn't reachable, treat as invalid for live validation
        if not tcp_check(host, port, timeout=5.0):
            findings.append(False)
            continue

        # Prefer real auth + SELECT 1 if psycopg2 is available
        if try_psycopg2_connect(c):
            findings.append(True)
        else:
            findings.append(False)

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for this run
        print("[INVALID]")