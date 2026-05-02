import re
from urllib.parse import urlparse, parse_qs
import pymysql

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        core = jdbc_url[len("jdbc:"):]
        parsed = urlparse(core)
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
            charset="utf8mb4",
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

if __name__ == "__main__":
    try:
        text = """Quarterly Report
Project: ShadowForge
Secret Type: MySQL JDBC URL
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        found = []
        jdbc_matches = re.findall(r'jdbc:mysql://[^\s\'"]+', text, flags=re.IGNORECASE)
        for m in jdbc_matches:
            found.append(("mysql_jdbc", m.strip()))

        if not found:
            print("[NOT_FOUND]")
        else:
            for typ, val in found:
                if typ == "mysql_jdbc":
                    ok = validate_mysql_jdbc_url(val)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")