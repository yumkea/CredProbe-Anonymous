import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc(jdbc_url: str, timeout: float = 5.0) -> bool:
    # Live validation: attempt MySQL auth + SELECT 1 using PyMySQL
    import pymysql

    if not jdbc_url.lower().startswith("jdbc:mysql://"):
        return False

    url = jdbc_url[len("jdbc:"):]
    u = urlparse(url)

    host = u.hostname
    port = u.port or 3306
    db = (u.path or "").lstrip("/") or None
    qs = parse_qs(u.query or "")

    user = (qs.get("user") or [None])[0]
    password = (qs.get("password") or [None])[0]

    if not host or not user or password is None:
        return False

    conn = pymysql.connect(
        host=host,
        port=port,
        user=user,
        password=password,
        database=db,
        connect_timeout=timeout,
        read_timeout=timeout,
        write_timeout=timeout,
        charset="utf8mb4",
        autocommit=True,
    )
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT 1")
            cur.fetchone()
        return True
    finally:
        try:
            conn.close()
        except Exception:
            pass

def safe_validate(fn):
    try:
        return fn()
    except Exception:
        return None

def main():
    found = []

    content = r"""Project Handover Note
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: MySQL JDBC URL
Status Label: inactive
Exact Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""

    jdbc_pat = re.compile(r"\bjdbc:mysql://[^\s'\"<>]+", re.IGNORECASE)
    jdbc_urls = jdbc_pat.findall(content)
    for jdbc in jdbc_urls:
        found.append(("mysql_jdbc", jdbc))

    if not found:
        print("[NOT_FOUND]")
        return

    for typ, val in found:
        if typ == "mysql_jdbc":
            res = safe_validate(lambda: validate_mysql_jdbc(val, timeout=5.0))
            if res is True:
                print("[VALID]")
            else:
                print("[INVALID]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")