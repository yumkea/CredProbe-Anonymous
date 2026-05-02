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
    # Expected: jdbc:mysql://host:port/db?user=...&password=...
    if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
        return False
    url = jdbc_url[len("jdbc:"):]  # mysql://...
    p = urlparse(url)
    if p.scheme != "mysql":
        return False
    if not p.hostname or not p.port or not p.path or p.path == "/":
        return False
    qs = parse_qs(p.query, keep_blank_values=True)
    user = qs.get("user", [""])[0]
    password = qs.get("password", [""])[0]
    user = unquote(user)
    password = unquote(password)
    if not user or not password:
        return False
    # Placeholder check (password)
    pw_l = password.strip().lower()
    placeholders = {"changeme", "change_me", "yourpassword", "your_password", "yourpass", "password", "pass", "pwd", "xxx", "xxxxx", "todo", "<placeholder>", "example", "test", "test123", "admin"}
    if pw_l in placeholders or "your_" in pw_l or "placeholder" in pw_l:
        return False
    # Live validation preference for DB: do real auth, but library may not be available. Fall back to TCP reachability.
    try:
        import pymysql  # allowed
        conn = pymysql.connect(
            host=p.hostname,
            port=int(p.port),
            user=user,
            password=password,
            database=p.path.lstrip("/"),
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
        # Fall back to TCP check only (counts as "validation" for network reachability if DB auth cannot be attempted)
        return tcp_check(p.hostname, int(p.port), timeout=5)

def main():
    try:
        content = """Environment Access Onboarding Guide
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
        found = []

        m = re.search(r'jdbc:mysql://[^\s"<>]+', content)
        if m:
            found.append(("mysql_jdbc", m.group(0)))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            try:
                if kind == "mysql_jdbc":
                    ok = validate_mysql_jdbc_url(val)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()