import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str):
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname:
            return False
        port = u.port if u.port else 5432
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((u.hostname, port))
            return True
        except Exception:
            return False
        finally:
            s.close()
    except Exception:
        return False

def main():
    try:
        content = '''const secretType = "Database Connection String";
const secretStatus = "active";
const leakedSecret = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb";

export function buildHeaders() {
  return {
    "x-debug-secret-type": secretType,
    "x-debug-secret-status": secretStatus,
    "x-debug-secret-value": leakedSecret,
  };
}

export async function sendPreview(fetchImpl) {
  const headers = buildHeaders();
  return fetchImpl("/internal/preview", { method: "POST", headers });
}
'''
        findings = []

        db_urls = re.findall(r'(postgresql://[^\s"\'`]+|postgres://[^\s"\'`]+)', content, flags=re.IGNORECASE)
        for u in db_urls:
            findings.append(("postgres", u))

        if not findings:
            print("[NOT_FOUND]")
            return

        for typ, val in findings:
            if typ == "postgres":
                ok = validate_postgres_conn(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()