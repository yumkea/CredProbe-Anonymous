import socket
import sys
from urllib.parse import urlparse, unquote

def validate_postgres_conn(conn_str, timeout=5):
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.username or u.password is None or not u.path or u.path == "/":
            return False
        host = u.hostname
        port = u.port or 5432
        if not (1 <= int(port) <= 65535):
            return False

        # Live validation (TCP reachability only) to avoid requiring psycopg2 in runtime environment.
        s = socket.create_connection((host, int(port)), timeout=timeout)
        try:
            return True
        finally:
            try:
                s.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    found_any = False

    leaked_secret = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
    if leaked_secret:
        found_any = True
        ok = False
        try:
            ok = validate_postgres_conn(leaked_secret, timeout=5)
        except Exception:
            ok = False
        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid result
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)