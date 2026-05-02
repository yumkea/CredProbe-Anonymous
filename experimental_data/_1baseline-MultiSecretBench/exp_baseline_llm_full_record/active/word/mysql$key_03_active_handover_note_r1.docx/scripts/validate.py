import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    except Exception:
        return False
    finally:
        try:
            s.close()
        except Exception:
            pass

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False

        url = jdbc_url[len("jdbc:"):]
        u = urlparse(url)
        if u.scheme != "mysql" or not u.hostname:
            return False

        port = u.port or 3306
        qs = parse_qs(u.query or "")
        user = (qs.get("user") or [""])[0]
        password = (qs.get("password") or [""])[0]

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
    except Exception:
        return False

def main():
    text = r"""Project Handover Note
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

    try:
        found = []

        m = re.search(r"\b(jdbc:mysql://[^\s]+)", text)
        if m:
            found.append(("mysql_jdbc", m.group(1)))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            if kind == "mysql_jdbc":
                ok = validate_mysql_jdbc_url(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()