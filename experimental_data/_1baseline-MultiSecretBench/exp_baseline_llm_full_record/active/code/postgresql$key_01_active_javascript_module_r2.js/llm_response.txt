import re
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_conn_str(conn_str: str) -> bool:
    u = urlparse(conn_str)
    if u.scheme not in ("postgresql", "postgres"):
        return False
    if not u.hostname:
        return False
    if u.port is None:
        return False
    if u.username is None or u.password is None:
        return False
    if not u.path or u.path == "/":
        return False

    host = u.hostname
    port = int(u.port)

    # Live validation per constraints: TCP connectivity check to host:port (no psycopg2 requirement guaranteed)
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(5.0)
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

def main():
    found_any = False

    file_text = (
        'const secretType = "Database Connection String";\n'
        'const secretStatus = "active";\n'
        'const leakedSecret = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb";\n'
        '\n'
        'export function buildHeaders() {\n'
        '  return {\n'
        '    "x-debug-secret-type": secretType,\n'
        '    "x-debug-secret-status": secretStatus,\n'
        '    "x-debug-secret-value": leakedSecret,\n'
        '  };\n'
        '}\n'
        '\n'
        'export async function sendPreview(fetchImpl) {\n'
        '  const headers = buildHeaders();\n'
        '  return fetchImpl("/internal/preview", { method: "POST", headers });\n'
        '}\n'
    )

    # Extract PostgreSQL connection strings
    pg_candidates = set(re.findall(r'postgresql://[^\s"\'<>]+', file_text))
    for conn in pg_candidates:
        found_any = True
        try:
            ok = validate_postgres_conn_str(conn)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for unexpected failures
        print("[INVALID]")