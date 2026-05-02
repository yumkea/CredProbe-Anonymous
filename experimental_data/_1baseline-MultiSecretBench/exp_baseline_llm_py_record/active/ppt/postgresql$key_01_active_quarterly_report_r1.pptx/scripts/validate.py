import re
import sys
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn(conn_str):
    try:
        try:
            import psycopg2
        except Exception:
            psycopg2 = None

        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        user = u.username
        password = u.password
        dbname = (u.path or "").lstrip("/") or None
        if not (host and user and password and dbname):
            return False

        if psycopg2 is not None:
            try:
                conn = psycopg2.connect(
                    host=host,
                    port=port,
                    user=user,
                    password=password,
                    dbname=dbname,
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
                return False
        else:
            return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def main():
    try:
        findings = []

        text = """Quarterly Report
Project: ShadowForge
Secret Type: Database Connection String
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""

        m = re.search(r'\b(postgresql://[^\s]+)', text)
        if m:
            conn = m.group(1)
            findings.append(("postgres_conn", conn))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "postgres_conn":
                ok = validate_postgres_conn(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)