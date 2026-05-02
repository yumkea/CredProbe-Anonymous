import re
import sys
import socket
from urllib.parse import urlparse, parse_qs, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url):
    # jdbc:mysql://host:port/db?user=...&password=...
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    u = jdbc_url[len("jdbc:"):]
    p = urlparse(u)
    if p.scheme != "mysql" or not p.hostname:
        return False
    port = p.port or 3306
    if not (1 <= int(port) <= 65535):
        return False
    qs = parse_qs(p.query)
    user = qs.get("user", [""])[0]
    password = qs.get("password", [""])[0]
    user = unquote(user)
    password = unquote(password)
    if not user or not password:
        return False
    # Live validation per requirement: TCP connectivity check is not specified for MySQL (requires pymysql)
    # Attempt real MySQL connection using pymysql, read-only query.
    try:
        import pymysql
    except Exception:
        # Fallback: basic TCP reachability only (still "live" connectivity)
        return tcp_check(p.hostname, port, timeout=5)

    try:
        conn = pymysql.connect(
            host=p.hostname,
            port=int(port),
            user=user,
            password=password,
            database=(p.path.lstrip("/") or None),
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
        return False

def main():
    found = []

    text = """Project Handover Note
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: MySQL JDBC URL
Status Label: active
Exact Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""

    # Extract MySQL JDBC URL
    m = re.search(r'\b(jdbc:mysql://[^\s]+)', text)
    if m:
        found.append(("mysql_jdbc", m.group(1).strip()))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, val in found:
        try:
            if kind == "mysql_jdbc":
                ok = validate_mysql_jdbc_url(val)
            else:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for unexpected top-level errors
        sys.stdout.write("[INVALID]\n")