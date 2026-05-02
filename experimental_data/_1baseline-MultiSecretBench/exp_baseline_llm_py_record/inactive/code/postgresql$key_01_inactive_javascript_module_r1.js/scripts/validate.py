import re
import sys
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

def validate_postgres_conn(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        host = p.hostname
        port = p.port or 5432
        user = unquote(p.username or "")
        password = unquote(p.password or "")
        dbname = (p.path or "").lstrip("/")
        if not host or not user or not password or not dbname:
            return False

        try:
            import psycopg2
        except Exception:
            return False

        try:
            conn = psycopg2.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                dbname=dbname,
                connect_timeout=5,
                sslmode="prefer",
            )
            try:
                cur = conn.cursor()
                try:
                    cur.execute("SELECT 1")
                    _ = cur.fetchone()
                    return True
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
            try:
                if tcp_connect(host, port, timeout=5):
                    return False
            except Exception:
                pass
            return False
    except Exception:
        return False

def main():
    try:
        text = 'const secretType = "Database Connection String";\nconst secretStatus = "inactive";\nconst leakedSecret = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb";\n\nexport function buildHeaders() {\n  return {\n    "x-debug-secret-type": secretType,\n    "x-debug-secret-status": secretStatus,\n    "x-debug-secret-value": leakedSecret,\n  };\n}\n\nexport async function sendPreview(fetchImpl) {\n  const headers = buildHeaders();\n  return fetchImpl("/internal/preview", { method: "POST", headers });\n}\n'
        findings = []

        m = re.search(r'postgres(?:ql)?://[^\s"\'<>]+', text)
        if m:
            findings.append(("postgres", m.group(0)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, val in findings:
            if kind == "postgres":
                ok = validate_postgres_conn(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)