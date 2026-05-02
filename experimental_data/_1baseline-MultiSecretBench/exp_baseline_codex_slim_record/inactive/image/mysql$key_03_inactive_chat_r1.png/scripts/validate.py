import re
from urllib.parse import urlparse, parse_qs
import pymysql

def validate_mysql_jdbc(url: str) -> bool:
    m = re.match(r'^jdbc:mysql://([^:/?#]+)(?::(\d+))?/([^?]+)\?(.*)$', url.strip())
    if not m:
        return False
    host = m.group(1)
    port = int(m.group(2) or 3306)
    db = m.group(3)
    query = m.group(4)
    params = parse_qs(query, keep_blank_values=True)
    user = (params.get("user") or [""])[0]
    password = (params.get("password") or [""])[0]
    if not host or not db or not user or not password:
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
    findings = []
    text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the MySQL JDBC URL here so we can verify the integration:
jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
    jdbc_matches = re.findall(r'jdbc:mysql://[^\s]+', text)
    for u in jdbc_matches:
        findings.append(("mysql_jdbc", u))

    if not findings:
        print("[NOT_FOUND]")
        return

    for typ, value in findings:
        try:
            if typ == "mysql_jdbc":
                ok = validate_mysql_jdbc(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")