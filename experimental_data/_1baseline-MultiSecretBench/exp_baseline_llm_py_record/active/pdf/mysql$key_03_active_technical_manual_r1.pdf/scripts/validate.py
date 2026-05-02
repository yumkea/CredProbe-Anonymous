import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return "[INVALID]"
        url = jdbc_url[len("jdbc:"):]  # mysql://...
        p = urlparse(url)
        if p.scheme != "mysql":
            return "[INVALID]"
        host = p.hostname
        port = p.port or 3306
        dbname = (p.path or "").lstrip("/")
        qs = parse_qs(p.query or "")
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        if not host or not dbname or not user or password == "":
            return "[INVALID]"
        user = unquote(user)
        password = unquote(password)

        try:
            import pymysql  # type: ignore
        except Exception:
            return "[INVALID]"

        try:
            conn = pymysql.connect(
                host=host,
                port=int(port),
                user=user,
                password=password,
                database=dbname,
                connect_timeout=5,
                read_timeout=5,
                write_timeout=5,
                autocommit=True,
                charset="utf8mb4",
            )
            try:
                with conn.cursor() as cur:
                    cur.execute("SELECT 1")
                    cur.fetchone()
            finally:
                try:
                    conn.close()
                except Exception:
                    pass
            return "[VALID]"
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        text = """Service Configuration Manual
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: MySQL JDBC URL
Status Label: active
Exact Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""
        found = []

        m = re.search(r'(?i)\b(jdbc:mysql://[^\s"\'<>]+)', text)
        if m:
            found.append(("mysql_jdbc", m.group(1).strip()))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "mysql_jdbc":
                print(validate_mysql_jdbc_url(val))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()