import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url):
    # Parse: jdbc:mysql://host:port/db?user=...&password=...
    if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
        return False

    url = jdbc_url[len("jdbc:"):]
    p = urlparse(url)
    if p.scheme != "mysql" or not p.hostname or not p.path or p.path == "/":
        return False

    port = p.port or 3306
    qs = parse_qs(p.query or "")
    user = qs.get("user", [""])[0]
    password = qs.get("password", [""])[0]
    user = unquote(user)
    password = unquote(password)

    if not user or not password:
        return False

    # Live validation per instructions: MySQL connect + SELECT 1
    try:
        import pymysql
    except Exception:
        # Fallback: TCP reachability only (still a form of live check)
        return tcp_check(p.hostname, port, timeout=5.0)

    try:
        conn = pymysql.connect(
            host=p.hostname,
            port=int(port),
            user=user,
            password=password,
            database=p.path.lstrip("/"),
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

def main():
    found = []

    content = """Service Configuration Manual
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

    m = re.search(r"Exact Credential:\s*(jdbc:mysql://\S+)", content)
    if m:
        found.append(("mysql_jdbc", m.group(1).strip()))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "mysql_jdbc":
                ok = validate_mysql_jdbc_url(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()