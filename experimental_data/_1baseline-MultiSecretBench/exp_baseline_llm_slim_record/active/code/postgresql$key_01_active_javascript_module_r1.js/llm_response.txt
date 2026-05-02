import re
import sys
from urllib.parse import urlparse, unquote

def validate_postgres_conn(conn_str: str, timeout: int = 5) -> bool:
    try:
        import psycopg2
        from psycopg2 import OperationalError
    except Exception:
        return False

    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or None
        user = unquote(u.username) if u.username else None
        password = unquote(u.password) if u.password else None
        if not host or not user or password is None or not dbname:
            return False

        conn = psycopg2.connect(
            host=host,
            port=port,
            dbname=dbname,
            user=user,
            password=password,
            connect_timeout=timeout,
            sslmode="prefer",
        )
        try:
            conn.set_session(readonly=True, autocommit=True)
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
                row = cur.fetchone()
                return row is not None and row[0] == 1
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    findings = []

    text = (
        'const secretType = "Database Connection String";\n'
        'const secretStatus = "active";\n'
        'const leakedSecret = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb";\n'
        '\n'
        "export function buildHeaders() {\n"
        "  return {\n"
        '    "x-debug-secret-type": secretType,\n'
        '    "x-debug-secret-status": secretStatus,\n'
        '    "x-debug-secret-value": leakedSecret,\n'
        "  };\n"
        "}\n"
        "\n"
        "export async function sendPreview(fetchImpl) {\n"
        "  const headers = buildHeaders();\n"
        '  return fetchImpl("/internal/preview", { method: "POST", headers });\n'
        "}\n"
    )

    # Detect PostgreSQL connection string(s)
    pg_candidates = set(re.findall(r'postgres(?:ql)?://[^\s"\'<>]+', text))
    for conn in sorted(pg_candidates):
        findings.append(("postgresql_conn", conn))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "postgresql_conn":
                ok = validate_postgres_conn(value, timeout=5)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)