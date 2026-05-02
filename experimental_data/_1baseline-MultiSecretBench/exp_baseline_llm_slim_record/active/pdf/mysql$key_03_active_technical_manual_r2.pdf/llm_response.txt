import re
import sys
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url):
    if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
        return False
    try:
        u = urlparse(jdbc_url[len("jdbc:"):])
        if u.scheme != "mysql":
            return False
        host = u.hostname
        port = u.port if u.port is not None else 3306
        db = (u.path or "").lstrip("/")
        if not host or not db:
            return False
        qs = parse_qs(u.query or "")
        user = (qs.get("user", [""])[0] or "")
        pwd = (qs.get("password", [""])[0] or "")
        if not user or not pwd:
            return False
        # Live validation requirement for MySQL: attempt actual connection + SELECT 1.
        # But constraints allow only listed libs; if pymysql available, try; else fallback to TCP check.
        try:
            import pymysql
            conn = pymysql.connect(
                host=host,
                port=port,
                user=user,
                password=pwd,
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
                try:
                    conn.close()
                except Exception:
                    pass
        except Exception:
            # If connection fails for any reason, treat as INVALID (auth failure or unreachable).
            return False
    except Exception:
        return False

def main():
    found = []

    text = r"""Service Configuration Manual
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

    # Extract MySQL JDBC URLs
    jdbc_mysql = re.findall(r'jdbc:mysql://[^\s\'"]+', text)
    for v in jdbc_mysql:
        found.append(("mysql_jdbc", v))

    if not found:
        print("[NOT_FOUND]")
        return

    for typ, val in found:
        ok = False
        try:
            if typ == "mysql_jdbc":
                ok = validate_mysql_jdbc_url(val)
            else:
                ok = False
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for a safe default.
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)