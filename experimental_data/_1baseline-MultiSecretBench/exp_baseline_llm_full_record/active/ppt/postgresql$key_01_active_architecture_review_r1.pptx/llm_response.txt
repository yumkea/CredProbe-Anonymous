import re
import sys
from urllib.parse import urlparse
import socket

try:
    import psycopg2
except Exception:
    psycopg2 = None

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres(conn_str, timeout=5):
    # Parse and minimal sanity checks
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.path or u.path == "/":
            return False
        if u.username is None or u.password is None:
            return False
        port = u.port or 5432
        # Live validation: attempt connect + SELECT 1
        if psycopg2 is None:
            # Fall back to TCP reachability if driver unavailable
            return tcp_check(u.hostname, port, timeout=timeout)
        try:
            conn = psycopg2.connect(
                conn_str,
                connect_timeout=timeout,
                options="-c statement_timeout=3000"
            )
            try:
                conn.autocommit = True
                cur = conn.cursor()
                cur.execute("SELECT 1;")
                row = cur.fetchone()
                cur.close()
                return row == (1,)
            finally:
                conn.close()
        except Exception:
            return False
    except Exception:
        return False

def main():
    text = """Architecture Review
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
    conn_strings = []
    m = re.search(r'Credential:\s*(postgres(?:ql)?://[^\s]+)', text, re.IGNORECASE)
    if m:
        conn_strings.append(m.group(1).strip())

    outputs = []
    for cs in conn_strings:
        try:
            ok = validate_postgres(cs, timeout=5)
            outputs.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; emit a conservative single INVALID in case of unexpected error
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)
    sys.exit(0)