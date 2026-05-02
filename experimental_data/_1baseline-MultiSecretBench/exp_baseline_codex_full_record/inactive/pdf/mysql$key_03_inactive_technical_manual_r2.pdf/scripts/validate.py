import re
from urllib.parse import urlparse, parse_qs
import pymysql

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        core = jdbc_url[len("jdbc:"):]  # mysql://...
        parsed = urlparse(core)
        if parsed.scheme != "mysql" or not parsed.hostname or not parsed.port:
            return False
        qs = parse_qs(parsed.query)
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        db = (parsed.path or "").lstrip("/")
        if not user or not password or not db:
            return False
        try:
            conn = pymysql.connect(
                host=parsed.hostname,
                port=int(parsed.port),
                user=user,
                password=password,
                database=db,
                connect_timeout=5,
                read_timeout=5,
                write_timeout=5,
                autocommit=True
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
    except Exception:
        return False

if __name__ == "__main__":
    try:
        text = """Service Configuration Manual
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: MySQL JDBC URL
Status Label: inactive
Exact Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation."""
        pattern = r'jdbc:mysql://[^\s]+'
        found = re.findall(pattern, text)
        if not found:
            print("[NOT_FOUND]")
        else:
            for cred in found:
                ok = validate_mysql_jdbc_url(cred)
                print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")