import re
from urllib.parse import urlparse
import socket

def validate_postgres_conn(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.port or not p.username or p.password is None:
            return False
        if not p.path or p.path == "/":
            return False
        try:
            s = socket.create_connection((p.hostname, p.port), timeout=5)
            s.close()
            return True
        except Exception:
            return False
    except Exception:
        return False

def main():
    try:
        content = '''const secretType = "Database Connection String";
const secretStatus = "inactive";
const leakedSecret = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb";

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

        pg_matches = re.findall(r'postgres(?:ql)?://[^\s"\'`]+', content, flags=re.IGNORECASE)
        for m in pg_matches:
            findings.append(("postgres", m))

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