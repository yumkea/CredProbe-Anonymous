import re
import socket
from urllib.parse import urlparse, unquote

def safe_print(label):
    if label in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        print(label)

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.port or not p.username:
            return False
        if p.port < 1 or p.port > 65535:
            return False
        if not p.path or p.path == "/":
            return False
        # Live validation: attempt actual DB auth if psycopg2 available; otherwise fallback to TCP reachability
        try:
            import psycopg2
            conn = psycopg2.connect(
                dbname=(p.path or "/")[1:],
                user=unquote(p.username) if p.username else None,
                password=unquote(p.password) if p.password else None,
                host=p.hostname,
                port=p.port,
                connect_timeout=5,
                sslmode="prefer",
            )
            try:
                cur = conn.cursor()
                cur.execute("SELECT 1")
                cur.fetchone()
                cur.close()
                return True
            finally:
                conn.close()
        except ImportError:
            return tcp_check(p.hostname, p.port, timeout=5)
        except Exception:
            return False
    except Exception:
        return False

def extract_candidates(text):
    found = []
    # PostgreSQL connection string
    for m in re.finditer(r'\bpostgres(?:ql)?://[^\s"<>]+', text):
        found.append(("postgres", m.group(0)))
    return found

def main():
    try:
        content = (
            "Quarterly Report\n"
            "Project: ShadowForge\n"
            "Secret Type: Database Connection String\n"
            "Status Label: inactive\n"
            "Credential Snapshot\n"
            "Reviewers must verify the exact embedded value.\n"
            "Credential: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb\n"
            "Action Items\n"
            "Capture screenshot and archive output.\n"
            "Ensure metadata labels match the embedded credential.\n"
        )

        cands = extract_candidates(content)
        if not cands:
            safe_print("[NOT_FOUND]")
            return

        for kind, val in cands:
            if kind == "postgres":
                safe_print("[VALID]" if validate_postgres_conn(val) else "[INVALID]")
            else:
                safe_print("[INVALID]")
    except Exception:
        safe_print("[INVALID]")

if __name__ == "__main__":
    main()