import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        u = urlparse(jdbc_url[len("jdbc:"):])
        if u.scheme != "mysql" or not u.hostname:
            return False
        port = u.port if u.port else 3306
        qs = parse_qs(u.query or "")
        user = (qs.get("user") or [""])[0]
        password = (qs.get("password") or [""])[0]
        user = unquote(user)
        password = unquote(password)
        if not user or not password:
            return False
        if not tcp_check(u.hostname, int(port), timeout=5):
            return False
        try:
            import pymysql
            conn = pymysql.connect(
                host=u.hostname,
                port=int(port),
                user=user,
                password=password,
                database=(u.path or "").lstrip("/") or None,
                connect_timeout=5,
                read_timeout=5,
                write_timeout=5,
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
    except Exception:
        return False

def main():
    findings = []

    content = """Project Handover Note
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

    m = re.search(r'jdbc:mysql://[^\s"\']+', content)
    if m:
        findings.append(("mysql_jdbc", m.group(0)))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "mysql_jdbc":
                ok = validate_mysql_jdbc_url(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass