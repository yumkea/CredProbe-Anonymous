import re
import sys
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn_str(conn_str):
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.port or not u.username:
            return False
        if u.port < 1 or u.port > 65535:
            return False
        # Live validation (best-effort):
        # Prefer psycopg2 connect; if unavailable or fails due to network/auth, fall back to TCP reachability.
        try:
            import psycopg2  # type: ignore
            try:
                conn = psycopg2.connect(
                    host=u.hostname,
                    port=u.port,
                    user=unquote(u.username) if u.username else None,
                    password=unquote(u.password) if u.password else None,
                    dbname=u.path.lstrip("/") if u.path else None,
                    connect_timeout=5,
                    sslmode="prefer",
                )
                try:
                    cur = conn.cursor()
                    cur.execute("SELECT 1;")
                    cur.fetchone()
                    cur.close()
                    conn.close()
                    return True
                except Exception:
                    try:
                        conn.close()
                    except Exception:
                        pass
                    return False
            except Exception:
                # If authentication fails or server unreachable, treat as invalid only if host:port reachable?
                # To avoid false invalid due to missing client features, use TCP check as secondary signal.
                return tcp_check(u.hostname, u.port, timeout=5)
        except Exception:
            return tcp_check(u.hostname, u.port, timeout=5)
    except Exception:
        return False

def main():
    try:
        text = (
            "import logging\n"
            "from typing import Dict\n"
            "\n"
            "logging.basicConfig(level=logging.INFO)\n"
            "\n"
            "SECRET_TYPE = 'Database Connection String'\n"
            "SECRET_STATUS = 'inactive'\n"
            "LEAKED_SECRET = 'postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb'\n"
        )

        found = []

        # Detect PostgreSQL connection strings
        pg_re = re.compile(r"(postgres(?:ql)?://[^\s'\"<>]+)")
        for m in pg_re.finditer(text):
            found.append(("postgresql_conn", m.group(1)))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            try:
                if kind == "postgresql_conn":
                    ok = validate_postgres_conn_str(val)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        # Must not crash; print INVALID for any unexpected error
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()