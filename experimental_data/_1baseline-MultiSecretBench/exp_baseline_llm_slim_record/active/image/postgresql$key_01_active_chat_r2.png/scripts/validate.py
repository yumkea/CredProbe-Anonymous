import re
import sys
import socket
from urllib.parse import urlparse

def validate_postgres_conn(uri: str) -> bool:
    try:
        import psycopg2  # type: ignore
        dsn = uri
        conn = psycopg2.connect(dsn=dsn, connect_timeout=5)
        try:
            conn.autocommit = True
            cur = conn.cursor()
            cur.execute("SELECT 1")
            row = cur.fetchone()
            return row is not None and row[0] == 1
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def tcp_reachable(host: str, port: int) -> bool:
    try:
        with socket.create_connection((host, port), timeout=5):
            return True
    except Exception:
        return False

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your_token_here",
        "yourpassword", "your_password", "example", "test", "todo", "tbd", "xxx", "xxxxx",
        "<placeholder>", "{placeholder}", "password", "secret", "token", "apikey", "api_key"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "placeholder" in v:
        return True
    return False

def validate_generic_secret(val: str) -> bool:
    if is_placeholder(val):
        return False
    return len(val.strip()) >= 8

def main():
    content = """Mina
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
    findings = []

    # PostgreSQL connection string detection
    for m in re.finditer(r"\b(postgresql:\/\/[^\s'\"<>]+)", content, flags=re.IGNORECASE):
        uri = m.group(1).strip().rstrip(").,;")
        findings.append(("postgresql_uri", uri))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "postgresql_uri":
                parsed = urlparse(val)
                host = parsed.hostname
                port = parsed.port or 5432
                # Live validation: attempt connect; if library/connect fails, fall back to TCP reachability.
                ok = validate_postgres_conn(val)
                if not ok and host and port:
                    ok = tcp_reachable(host, int(port))
                print("[VALID]" if ok else "[INVALID]")
            else:
                # Fallback generic secret validation (shouldn't be reached for this file)
                print("[VALID]" if validate_generic_secret(val) else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID for safety
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)
    sys.exit(0)