import re
import socket
from urllib.parse import urlparse, unquote

def tcp_connect(host, port, timeout=5):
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
    # Basic parse/format checks
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname:
            return False
        port = u.port if u.port is not None else 5432
        if not (1 <= int(port) <= 65535):
            return False
        user = unquote(u.username or "")
        pwd = unquote(u.password or "")
        dbname = (u.path or "").lstrip("/")
        if not user or not pwd or not dbname:
            return False
    except Exception:
        return False

    # Live validation: try psycopg2 connect + SELECT 1
    try:
        import psycopg2
        conn = psycopg2.connect(conn_str, connect_timeout=5)
        try:
            conn.autocommit = True
            cur = conn.cursor()
            cur.execute("SELECT 1;")
            _ = cur.fetchone()
            cur.close()
        finally:
            conn.close()
        return True
    except Exception:
        return False

def main():
    outputs = []
    text = 'const secretType = "Database Connection String";\nconst secretStatus = "inactive";\nconst leakedSecret = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb";\n\nexport function buildHeaders() {\n  return {\n    "x-debug-secret-type": secretType,\n    "x-debug-secret-status": secretStatus,\n    "x-debug-secret-value": leakedSecret,\n  };\n}\n\nexport async function sendPreview(fetchImpl) {\n  const headers = buildHeaders();\n  return fetchImpl("/internal/preview", { method: "POST", headers });\n}\n'

    # Extract PostgreSQL connection string(s)
    conn_candidates = set(re.findall(r'(postgres(?:ql)?://[^\s"\'<>]+)', text))
    # Also include the known literal from the file (hardcoded)
    conn_candidates.add("postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb")

    for conn_str in sorted(conn_candidates):
        # Prefer under-reporting: require it to look like user:pass@host/db
        if not re.match(r'^postgres(?:ql)?://[^:@/\s]+:[^@/\s]+@[^/\s:]+(?::\d+)?/[^?\s#]+', conn_str):
            continue
        ok = validate_postgres_conn_str(conn_str)
        outputs.append("[VALID]" if ok else "[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")