import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str, timeout=5):
    try:
        import psycopg2
    except Exception:
        psycopg2 = None

    parsed = urlparse(conn_str)
    if parsed.scheme not in ("postgresql", "postgres"):
        return False

    if not parsed.hostname or not parsed.username or parsed.password is None:
        return False

    port = parsed.port or 5432
    dbname = parsed.path.lstrip("/") if parsed.path else ""

    if not dbname:
        return False

    if psycopg2 is None:
        try:
            s = socket.create_connection((parsed.hostname, port), timeout=timeout)
            s.close()
            return True
        except Exception:
            return False

    try:
        conn = psycopg2.connect(
            dbname=dbname,
            user=parsed.username,
            password=parsed.password,
            host=parsed.hostname,
            port=port,
            connect_timeout=timeout,
        )
        cur = conn.cursor()
        cur.execute("SELECT 1;")
        cur.fetchone()
        cur.close()
        conn.close()
        return True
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
        found = []

        db_matches = re.findall(r'postgres(?:ql)?://[^\s"\'`]+', content, flags=re.IGNORECASE)
        for m in db_matches:
            found.append(("postgres", m))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "postgres":
                ok = validate_postgres_conn(val, timeout=5)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()