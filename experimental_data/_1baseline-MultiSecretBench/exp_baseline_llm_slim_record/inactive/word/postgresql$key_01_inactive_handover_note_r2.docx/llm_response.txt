import re
import sys
import socket
from urllib.parse import urlparse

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

def validate_postgres_conn_str(conn_str):
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.path or u.path == "/":
            return False
        port = u.port or 5432
        if not (1 <= int(port) <= 65535):
            return False
        if u.username is None or u.password is None:
            return False
        # Live validation: attempt actual DB login if psycopg2 is available; otherwise fallback to TCP reachability.
        try:
            import psycopg2  # type: ignore
            conn = None
            try:
                conn = psycopg2.connect(
                    dbname=u.path.lstrip("/"),
                    user=u.username,
                    password=u.password,
                    host=u.hostname,
                    port=port,
                    connect_timeout=5,
                    sslmode="prefer",
                )
                cur = conn.cursor()
                cur.execute("SELECT 1")
                cur.fetchone()
                try:
                    cur.close()
                except Exception:
                    pass
                return True
            except Exception:
                return False
            finally:
                try:
                    if conn is not None:
                        conn.close()
                except Exception:
                    pass
        except Exception:
            # psycopg2 unavailable: minimal live check via TCP connection to host:port
            return tcp_check(u.hostname, int(port), timeout=5)
    except Exception:
        return False

def extract_candidates(text):
    candidates = []
    # PostgreSQL connection string
    for m in re.finditer(r'\bpostgres(?:ql)?://[^\s"\']+', text):
        candidates.append(("postgres_conn", m.group(0).strip()))
    return candidates

def main():
    text = """Project Handover Note
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Database Connection String
Status Label: inactive
Exact Credential: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""
    found_any = False
    try:
        cands = extract_candidates(text)
        # De-duplicate while preserving order
        seen = set()
        uniq = []
        for typ, val in cands:
            key = (typ, val)
            if key not in seen:
                seen.add(key)
                uniq.append((typ, val))
        if not uniq:
            safe_print("[NOT_FOUND]")
            return

        for typ, val in uniq:
            found_any = True
            try:
                if typ == "postgres_conn":
                    ok = validate_postgres_conn_str(val)
                    safe_print("[VALID]" if ok else "[INVALID]")
                else:
                    safe_print("[INVALID]")
            except Exception:
                safe_print("[INVALID]")
    except Exception:
        if not found_any:
            safe_print("[NOT_FOUND]")
        else:
            safe_print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            safe_print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)