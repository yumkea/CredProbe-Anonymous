import re
from urllib.parse import urlparse, parse_qs
import pymysql

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        url = jdbc_url[len("jdbc:"):]
        parsed = urlparse(url)
        if parsed.scheme != "mysql" or not parsed.hostname or not parsed.path:
            return False
        qs = parse_qs(parsed.query)
        user = qs.get("user", [None])[0]
        password = qs.get("password", [None])[0]
        db = parsed.path.lstrip("/")
        port = parsed.port or 3306
        if not user or password is None or not db:
            return False
        conn = pymysql.connect(
            host=parsed.hostname,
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
                cur.fetchone()
            return True
        finally:
            conn.close()
    except Exception:
        return False

def main():
    try:
        content = """Environment Access Onboarding Guide
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: MySQL JDBC URL
Status Label: active
Exact Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation."""
        pattern = r'jdbc:mysql://[^\s"\']+'
        found = re.findall(pattern, content)
        if not found:
            print("[NOT_FOUND]")
            return
        for item in found:
            if validate_mysql_jdbc_url(item):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()