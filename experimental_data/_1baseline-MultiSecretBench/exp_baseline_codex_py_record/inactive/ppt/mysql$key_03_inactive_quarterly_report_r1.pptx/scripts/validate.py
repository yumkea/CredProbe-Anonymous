import re
from urllib.parse import urlparse, parse_qs
import pymysql

def validate_mysql_jdbc(url):
    m = re.match(r'^jdbc:mysql://([^/?#:]+)(?::(\d+))?/([^?]+)\?(.*)$', url.strip())
    if not m:
        return False
    host = m.group(1)
    port = int(m.group(2)) if m.group(2) else 3306
    db = m.group(3)
    query = m.group(4)
    qs = parse_qs(query, keep_blank_values=True)
    user = qs.get("user", [""])[0]
    password = qs.get("password", [""])[0]
    if not host or not db or not user or password == "":
        return False
    try:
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
                _ = cur.fetchone()
            return True
        finally:
            conn.close()
    except Exception:
        return False

def main():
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
Ensure metadata labels match the embedded credential."""
        creds = re.findall(r'jdbc:mysql://[^\s]+', text)
        if not creds:
            print("[NOT_FOUND]")
            return
        for c in creds:
            print("[VALID]" if validate_mysql_jdbc(c) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()