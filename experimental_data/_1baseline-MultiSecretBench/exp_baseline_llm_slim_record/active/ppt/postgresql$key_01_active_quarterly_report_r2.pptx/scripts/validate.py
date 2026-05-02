import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(uri: str, timeout: float = 5.0) -> bool:
    try:
        import psycopg2
        dsn = uri
        conn = psycopg2.connect(dsn=dsn, connect_timeout=int(max(1, timeout)))
        try:
            conn.autocommit = True
            cur = conn.cursor()
            try:
                cur.execute("SELECT 1;")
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

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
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
    findings = []

    m = re.search(r'postgres(?:ql)?://[^\s<>"\']+', text, re.IGNORECASE)
    if m:
        uri = m.group(0).strip().rstrip(').,;')
        findings.append(("postgres_uri", uri))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "postgres_uri":
                u = urlparse(value)
                host = u.hostname
                port = u.port or 5432
                if not host:
                    print("[INVALID]")
                    continue
                if not tcp_reachable(host, port, timeout=5.0):
                    print("[INVALID]")
                    continue
                ok = validate_postgres_conn(value, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()