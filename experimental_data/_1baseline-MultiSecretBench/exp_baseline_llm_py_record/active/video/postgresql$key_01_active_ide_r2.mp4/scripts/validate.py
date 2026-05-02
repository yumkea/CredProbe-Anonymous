import sys
import re
import socket
from urllib.parse import urlparse, unquote

try:
    import psycopg2
except Exception:
    psycopg2 = None


LEAKED_SECRET = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"


def _parse_postgres_url(url: str):
    u = urlparse(url)
    if u.scheme not in ("postgresql", "postgres"):
        return None
    host = u.hostname
    port = u.port or 5432
    dbname = (u.path or "").lstrip("/") or None
    user = unquote(u.username) if u.username is not None else None
    password = unquote(u.password) if u.password is not None else None
    if not host or not dbname:
        return None
    return {"host": host, "port": port, "dbname": dbname, "user": user, "password": password}


def _tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    s = None
    try:
        s = socket.create_connection((host, int(port)), timeout=timeout)
        return True
    except Exception:
        return False
    finally:
        try:
            if s is not None:
                s.close()
        except Exception:
            pass


def validate_postgres_conn(url: str) -> bool:
    info = _parse_postgres_url(url)
    if not info:
        return False

    # If psycopg2 is unavailable, do a best-effort TCP reachability check.
    if psycopg2 is None:
        return _tcp_reachable(info["host"], info["port"], timeout=5.0)

    conn = None
    cur = None
    try:
        conn = psycopg2.connect(
            host=info["host"],
            port=info["port"],
            dbname=info["dbname"],
            user=info["user"],
            password=info["password"],
            connect_timeout=5,
            sslmode="prefer",
        )
        conn.autocommit = True
        cur = conn.cursor()
        cur.execute("SELECT 1;")
        row = cur.fetchone()
        return row is not None and row[0] == 1
    except Exception:
        return False
    finally:
        try:
            if cur is not None:
                cur.close()
        except Exception:
            pass
        try:
            if conn is not None:
                conn.close()
        except Exception:
            pass


def main():
    found = []

    # Detect PostgreSQL connection string(s) embedded in the provided content.
    # (Hardcoded because file I/O is forbidden.)
    text = (
        "import logging\n"
        "from typing import Dict\n"
        "SECRET_TYPE = 'Database Connection String'\n"
        "SECRET_STATUS = 'active'\n"
        f"LEAKED_SECRET = '{LEAKED_SECRET}'\n"
    )
    for m in re.finditer(r"(postgresql|postgres)://[^\s'\"<>]+", text):
        found.append(m.group(0))

    # De-duplicate while preserving order
    seen = set()
    found_unique = []
    for x in found:
        if x not in seen:
            seen.add(x)
            found_unique.append(x)

    if not found_unique:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for secret in found_unique:
        ok = False
        try:
            ok = validate_postgres_conn(secret)
        except Exception:
            ok = False
        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for the single detected item best-effort.
        # If nothing was detected before crash, still avoid throwing.
        sys.stdout.write("[INVALID]\n")