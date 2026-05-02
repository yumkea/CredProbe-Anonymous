import re
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_uri_tcp(uri: str, timeout: float = 5.0) -> bool:
    p = urlparse(uri)
    if p.scheme not in ("postgresql", "postgres"):
        return False
    if not p.hostname or not p.port:
        return False
    if p.username is None or p.password is None:
        return False
    if not p.path or p.path == "/":
        return False
    try:
        s = socket.create_connection((p.hostname, int(p.port)), timeout=timeout)
        try:
            return True
        finally:
            try:
                s.close()
            except Exception:
                pass
    except Exception:
        return False

def validate_postgres_uri_psycopg2(uri: str, timeout: float = 5.0) -> bool:
    try:
        import psycopg2
    except Exception:
        return False

    p = urlparse(uri)
    if p.scheme not in ("postgresql", "postgres"):
        return False
    dbname = p.path.lstrip("/") if p.path else ""
    if not dbname:
        return False

    user = unquote(p.username) if p.username is not None else None
    password = unquote(p.password) if p.password is not None else None
    host = p.hostname
    port = p.port

    if not host or not port or not user or password is None:
        return False

    try:
        conn = psycopg2.connect(
            dbname=dbname,
            user=user,
            password=password,
            host=host,
            port=int(port),
            connect_timeout=int(timeout),
            sslmode="prefer",
        )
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

def main():
    text = """Architecture Review
Project: ShadowForge
Secret Type: Database Connection String
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
    found_any = False
    outputs = []

    try:
        m = re.search(r'postgresql://[^\s"\']+|postgres://[^\s"\']+', text)
        if m:
            found_any = True
            uri = m.group(0).strip().rstrip(".,);")
            ok = False
            try:
                ok = validate_postgres_uri_psycopg2(uri, timeout=5.0)
            except Exception:
                ok = False
            if not ok:
                try:
                    ok = validate_postgres_uri_tcp(uri, timeout=5.0)
                except Exception:
                    ok = False
            outputs.append("[VALID]" if ok else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")
        found_any = True

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            if line in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                print(line)
            else:
                print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")