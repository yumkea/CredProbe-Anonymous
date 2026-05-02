import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.port or not p.username or p.password is None or not p.path or p.path == "/":
            return False
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    findings = []

    text = '''const secretType = "Database Connection String";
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

    conn_matches = re.findall(r'postgres(?:ql)?://[^\s"\'`]+', text, flags=re.IGNORECASE)
    for conn in conn_matches:
        findings.append(("postgres", conn))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        if kind == "postgres":
            print("[VALID]" if validate_postgres_conn(value) else "[INVALID]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")