import re
import sys
import socket
from urllib.parse import urlparse, unquote

FILE_TEXT = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

def safe_print(label):
    sys.stdout.write(label + "\n")

def tcp_check(host, port, timeout=5.0):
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
        user = unquote(u.username or "")
        pwd = unquote(u.password or "")
        db = (u.path or "").lstrip("/")
        if not host or not user or not pwd or not db:
            return False
        if port < 1 or port > 65535:
            return False
        return tcp_check(host, port, timeout=5.0)
    except Exception:
        return False

def main():
    try:
        findings = []

        # PostgreSQL connection string detection
        pg_re = re.compile(r'\b(postgresql|postgres)://[^\s\'"]+')
        for m in pg_re.finditer(FILE_TEXT):
            conn = m.group(0).strip().rstrip(").,;")
            findings.append(("postgres_conn", conn))

        if not findings:
            safe_print("[NOT_FOUND]")
            return

        for kind, value in findings:
            try:
                if kind == "postgres_conn":
                    ok = validate_postgres_conn_tcp(value)
                    safe_print("[VALID]" if ok else "[INVALID]")
                else:
                    safe_print("[INVALID]")
            except Exception:
                safe_print("[INVALID]")

    except Exception:
        safe_print("[INVALID]")

if __name__ == "__main__":
    main()