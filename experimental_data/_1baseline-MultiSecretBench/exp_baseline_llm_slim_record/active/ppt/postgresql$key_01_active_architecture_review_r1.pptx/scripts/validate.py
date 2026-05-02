import re
import sys
import socket
from urllib.parse import urlparse, unquote

def safe_print(label):
    sys.stdout.write(label + "\n")

def tcp_check(host, port, timeout=5.0):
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
        if not u.hostname or not u.path or u.path == "/":
            return False
        port = u.port or 5432
        if not (1 <= int(port) <= 65535):
            return False
        if u.username is None or u.password is None:
            return False

        # Attempt psycopg2 connection if available; otherwise fallback to TCP reachability.
        try:
            import psycopg2  # type: ignore
            dbname = u.path.lstrip("/")
            user = unquote(u.username)
            password = unquote(u.password)
            host = u.hostname
            conn = None
            try:
                conn = psycopg2.connect(
                    dbname=dbname,
                    user=user,
                    password=password,
                    host=host,
                    port=int(port),
                    connect_timeout=5,
                    sslmode="prefer",
                )
                cur = conn.cursor()
                cur.execute("SELECT 1")
                cur.fetchone()
                cur.close()
                conn.close()
                return True
            except Exception:
                try:
                    if conn is not None:
                        conn.close()
                except Exception:
                    pass
                return False
        except Exception:
            return tcp_check(u.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def find_postgres_conn_strings(text):
    # conservative URL match, avoid trailing punctuation
    pattern = re.compile(r'\bpostgres(?:ql)?://[^\s\'"<>]+', re.IGNORECASE)
    out = []
    for m in pattern.finditer(text):
        s = m.group(0).rstrip(").,;:]}")
        out.append(s)
    return out

def main():
    try:
        file_text = (
            "Architecture Review\n"
            "Project: ShadowForge\n"
            "Secret Type: Database Connection String\n"
            "Status Label: active\n"
            "Credential Snapshot\n"
            "Reviewers must verify the exact embedded value.\n"
            "Credential: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb\n"
            "Action Items\n"
            "Capture screenshot and archive output.\n"
            "Ensure metadata labels match the embedded credential.\n"
        )

        findings = []
        pg_conns = find_postgres_conn_strings(file_text)
        for cs in pg_conns:
            findings.append(("postgres", cs))

        if not findings:
            safe_print("[NOT_FOUND]")
            return

        for kind, value in findings:
            ok = False
            try:
                if kind == "postgres":
                    ok = validate_postgres_conn_str(value)
                else:
                    ok = False
            except Exception:
                ok = False
            safe_print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; print INVALID for robustness.
        safe_print("[INVALID]")

if __name__ == "__main__":
    main()