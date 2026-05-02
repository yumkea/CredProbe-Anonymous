import re
import sys
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_conn(uri: str, timeout: float = 5.0) -> bool:
    try:
        import psycopg2
        parsed = urlparse(uri)
        if parsed.scheme not in ("postgresql", "postgres"):
            return False
        host = parsed.hostname
        port = parsed.port or 5432
        dbname = (parsed.path or "").lstrip("/") or None
        user = unquote(parsed.username) if parsed.username else None
        password = unquote(parsed.password) if parsed.password else None
        if not host or not user or password is None or not dbname:
            return False
        conn = psycopg2.connect(
            host=host,
            port=port,
            dbname=dbname,
            user=user,
            password=password,
            connect_timeout=int(max(1, timeout)),
            sslmode="prefer",
        )
        try:
            conn.set_session(readonly=True, autocommit=True)
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                row = cur.fetchone()
                return bool(row and row[0] == 1)
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def find_postgres_uris(text: str):
    # Conservative: only take explicit postgres connection strings
    pattern = re.compile(r"\bpostgres(?:ql)?://[^\s'\"<>]+", re.IGNORECASE)
    uris = pattern.findall(text)
    cleaned = []
    for u in uris:
        u = u.strip().rstrip(").,;]")
        cleaned.append(u)
    # de-dup preserving order
    seen = set()
    out = []
    for u in cleaned:
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out

def main():
    try:
        file_text = (
            "Architecture Review\n"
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

        found_any = False

        pg_uris = find_postgres_uris(file_text)
        for uri in pg_uris:
            found_any = True
            ok = validate_postgres_conn(uri, timeout=5.0)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
    except Exception:
        # Must not crash; if something unexpected happens, under-report as NOT_FOUND or INVALID.
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()