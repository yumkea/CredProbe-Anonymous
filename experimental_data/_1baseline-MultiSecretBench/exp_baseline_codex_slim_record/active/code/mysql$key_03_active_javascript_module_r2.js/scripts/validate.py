import re
from urllib.parse import urlparse, parse_qs
import pymysql

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        url = jdbc_url[len("jdbc:"):]
        parsed = urlparse(url)
        if parsed.scheme != "mysql":
            return False
        host = parsed.hostname
        port = parsed.port or 3306
        db = parsed.path.lstrip("/") if parsed.path else ""
        qs = parse_qs(parsed.query or "")
        user = (qs.get("user") or [""])[0]
        password = (qs.get("password") or [""])[0]

        if not host or not db or not user or not password:
            return False

        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=db,
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
            cursorclass=pymysql.cursors.Cursor,
            autocommit=True,
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                row = cur.fetchone()
                return bool(row and row[0] == 1)
        finally:
            conn.close()
    except Exception:
        return False

def main():
    try:
        file_content = """const secretType = "MySQL JDBC URL";
const secretStatus = "active";
const leakedSecret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!";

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
"""
        findings = []

        jdbc_matches = re.findall(r'jdbc:mysql://[^\s"\'`]+', file_content, flags=re.IGNORECASE)
        for m in jdbc_matches:
            findings.append(("mysql_jdbc", m))

        if not findings:
            print("[NOT_FOUND]")
            return

        for typ, value in findings:
            if typ == "mysql_jdbc":
                ok = validate_mysql_jdbc_url(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()