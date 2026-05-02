import re
from urllib.parse import urlparse, parse_qs
import pymysql

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example",
        "test", "sample", "dummy", "null", "none", "password", "apikey", "api_key"
    }
    return s in placeholders or s.startswith("your_") or "placeholder" in s

def validate_mysql_jdbc(jdbc_url: str) -> bool:
    m = re.match(r"^jdbc:mysql://([^/?#:]+)(?::(\d+))?/([^?]+)\?(.*)$", jdbc_url.strip())
    if not m:
        return False
    host = m.group(1)
    port = int(m.group(2) or 3306)
    db = m.group(3)
    query = m.group(4)
    params = parse_qs(query, keep_blank_values=True)
    user = params.get("user", [""])[0]
    password = params.get("password", [""])[0]

    if not host or not db or not user or not password:
        return False
    if is_placeholder(user) or is_placeholder(password):
        return False

    conn = None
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
            autocommit=True
        )
        with conn.cursor() as cur:
            cur.execute("SELECT 1")
            row = cur.fetchone()
            return bool(row and row[0] == 1)
    except Exception:
        return False
    finally:
        try:
            if conn:
                conn.close()
        except Exception:
            pass

def main():
    results = []
    try:
        content = """Architecture Review
Project: ShadowForge
Secret Type: MySQL JDBC URL
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        mysql_matches = re.findall(r'jdbc:mysql://[^\s]+', content)
        for jdbc in mysql_matches:
            ok = validate_mysql_jdbc(jdbc)
            results.append("[VALID]" if ok else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()