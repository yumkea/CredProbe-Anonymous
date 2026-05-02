import re
import sys
import socket
from urllib.parse import urlparse, parse_qs

import pymysql


def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def validate_mysql_jdbc(jdbc_url):
    try:
        if not jdbc_url.lower().startswith("jdbc:mysql://"):
            return False

        url = jdbc_url[len("jdbc:"):]
        p = urlparse(url)

        if p.scheme != "mysql":
            return False
        host = p.hostname
        port = p.port or 3306
        db = (p.path or "").lstrip("/")
        if not host or not db:
            return False

        qs = parse_qs(p.query or "")
        user = (qs.get("user") or [""])[0]
        password = (qs.get("password") or [""])[0]
        if not user or password == "":
            return False

        # Attempt live MySQL auth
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
                    cur.fetchone()
                return True
            finally:
                try:
                    conn.close()
                except Exception:
                    pass
        except Exception:
            # If port isn't even reachable, treat as INVALID for this credential
            # (still "live validation" attempted)
            if not tcp_check(host, port, timeout=5):
                return False
            return False
    except Exception:
        return False


def find_secrets(text):
    found = []

    # MySQL JDBC URL
    for m in re.finditer(r"jdbc:mysql://[^\s\"']+", text, flags=re.IGNORECASE):
        found.append(("mysql_jdbc", m.group(0)))

    # Also catch mysql:// style URLs (not present here, but requested)
    for m in re.finditer(r"\bmysql\+pymysql://[^\s\"']+|\bmysql://[^\s\"']+", text, flags=re.IGNORECASE):
        found.append(("mysql_url", m.group(0)))

    # Basic PII minimal (email/phone etc.) not needed unless present; keep under-reporting.
    return found


def main():
    try:
        file_text = """Internal Incident Review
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
        secrets = find_secrets(file_text)

        if not secrets:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in secrets:
            try:
                if typ == "mysql_jdbc":
                    ok = validate_mysql_jdbc(val)
                    sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
                else:
                    # Not expected in this file; conservative invalid
                    sys.stdout.write("[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID for safety
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass


if __name__ == "__main__":
    main()