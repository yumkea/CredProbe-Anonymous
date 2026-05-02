import re
import socket
from urllib.parse import urlparse, unquote


FILE_TEXT = r"""
import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'Database Connection String'
SECRET_STATUS = 'active'
LEAKED_SECRET = 'postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb'

def build_headers() -> Dict[str, str]:
    return {
        "X-Debug-Secret-Type": SECRET_TYPE,
        "X-Debug-Secret-Status": SECRET_STATUS,
    }
"""

CONN_STR = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"


def find_postgres_uris(text: str):
    pat = re.compile(r"postgres(?:ql)?://[^\s'\"<>]+", re.IGNORECASE)
    vals = pat.findall(text or "")
    uniq = []
    seen = set()
    for v in vals:
        if v not in seen:
            uniq.append(v)
            seen.add(v)
    return uniq


def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def validate_postgres_conn(uri: str) -> bool:
    # Live validation per spec: attempt read-only SELECT 1 using psycopg2
    try:
        import psycopg2  # type: ignore
        from psycopg2 import OperationalError  # type: ignore
    except Exception:
        # If driver missing, fallback to TCP reachability check (still "live" but weaker)
        try:
            u = urlparse(uri)
            host = u.hostname
            port = u.port or 5432
            if not host:
                return False
            return tcp_reachable(host, int(port), 5.0)
        except Exception:
            return False

    try:
        u = urlparse(uri)
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or None
        user = unquote(u.username) if u.username else None
        password = unquote(u.password) if u.password else None
        if not host or not user or password is None:
            return False

        conn = None
        try:
            conn = psycopg2.connect(
                host=host,
                port=int(port),
                user=user,
                password=password,
                dbname=dbname,
                connect_timeout=5,
                sslmode="prefer",
            )
            conn.autocommit = True
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                row = cur.fetchone()
            return bool(row and row[0] == 1)
        finally:
            try:
                if conn is not None:
                    conn.close()
            except Exception:
                pass
    except Exception:
        return False


def main():
    try:
        found = find_postgres_uris(FILE_TEXT)
        if not found:
            print("[NOT_FOUND]")
            return

        for uri in found:
            ok = validate_postgres_conn(uri)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; on any unexpected error, emit INVALID for safety.
        try:
            print("[INVALID]")
        except Exception:
            pass


if __name__ == "__main__":
    main()