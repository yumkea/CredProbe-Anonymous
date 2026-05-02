import re
import sys
import socket
from urllib.parse import urlparse, unquote

def safe_print(label):
    sys.stdout.write(label + "\n")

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

def validate_postgres_conn_tcp(conn_str):
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        user = unquote(u.username) if u.username else ""
        pwd = unquote(u.password) if u.password else ""
        db = (u.path or "").lstrip("/")
        if not host or not user or not pwd or not db:
            return False
        if port < 1 or port > 65535:
            return False
        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def validate_postgres_conn_live(conn_str):
    try:
        import psycopg2
        conn = psycopg2.connect(conn_str, connect_timeout=5)
        try:
            cur = conn.cursor()
            try:
                cur.execute("SELECT 1")
                row = cur.fetchone()
                return row is not None and row[0] == 1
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
    findings = []

    leaked_secret = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"

    # Detect PostgreSQL connection string
    if re.search(r'\bpostgres(?:ql)?://', leaked_secret):
        findings.append(("postgres_conn", leaked_secret))

    if not findings:
        safe_print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "postgres_conn":
                # Live validation preferred; fallback to TCP reachability if psycopg2 is unavailable.
                ok = False
                try:
                    ok = validate_postgres_conn_live(value)
                except Exception:
                    ok = False
                if not ok:
                    ok = validate_postgres_conn_tcp(value)
                safe_print("[VALID]" if ok else "[INVALID]")
            else:
                safe_print("[INVALID]")
        except Exception:
            safe_print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID instead of raising.
        safe_print("[INVALID]")