import re
import socket
from urllib.parse import urlparse, unquote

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
        if not u.hostname or not u.port or not u.path or u.path == "/":
            return False
        if u.username is None or u.password is None:
            return False
        host = u.hostname
        port = int(u.port)
        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def main():
    try:
        findings = []

        text = (
            'const secretType = "Database Connection String";\n'
            'const secretStatus = "inactive";\n'
            'const leakedSecret = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb";\n'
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

        # Extract and validate PostgreSQL connection strings
        pg_urls = re.findall(r'postgres(?:ql)?://[^\s"\'<>]+', text)
        seen = set()
        for url in pg_urls:
            if url in seen:
                continue
            seen.add(url)
            ok = validate_postgres_conn_str(url)
            findings.append(ok)

        if not findings:
            print("[NOT_FOUND]")
            return

        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; print INVALID for this script-wide error as per requirements.
        print("[INVALID]")

if __name__ == "__main__":
    main()