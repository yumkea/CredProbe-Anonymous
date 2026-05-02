import socket
import sys
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn_string(conn):
    # Live validation per constraints: do a TCP connectivity check (no DB auth attempt required if psycopg2 unavailable/misconfigured)
    try:
        u = urlparse(conn)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.port:
            return False
        # Prefer psycopg2 SELECT 1 if possible; else fall back to TCP reachability.
        try:
            import psycopg2  # allowed
            try:
                conn_obj = psycopg2.connect(conn, connect_timeout=5)
                try:
                    cur = conn_obj.cursor()
                    cur.execute("SELECT 1;")
                    _ = cur.fetchone()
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
                # Auth failed / unreachable / SSL mismatch etc.
                return False
        except Exception:
            # Fallback: check reachability only
            return tcp_check(u.hostname, int(u.port), timeout=5)
    except Exception:
        return False

def main():
    results = []
    # Extracted from provided file content (hardcoded; no file I/O):
    pg_conn = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"

    # Validate the detected secret
    try:
        ok = validate_postgres_conn_string(pg_conn)
        results.append("[VALID]" if ok else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; must not print [ERROR]
        print("[INVALID]")
        sys.exit(0)