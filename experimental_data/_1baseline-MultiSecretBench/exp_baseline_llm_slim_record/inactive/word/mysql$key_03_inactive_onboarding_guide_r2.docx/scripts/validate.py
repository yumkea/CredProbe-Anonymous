import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v in ("", "x", "xx", "xxx", "xxxx", "changeme", "change_me", "todo", "tbd", "na", "n/a", "none", "null"):
        return True
    if "your_" in v and ("key" in v or "token" in v or "password" in v or "secret" in v):
        return True
    if "placeholder" in v or "<" in v or "example" in v or "sample" in v or "test" == v:
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return "[INVALID]"
        url = jdbc_url[len("jdbc:"):]
        p = urlparse(url)
        if p.scheme != "mysql":
            return "[INVALID]"
        host = p.hostname
        port = p.port or 3306
        dbname = (p.path or "").lstrip("/")
        if not host or not dbname:
            return "[INVALID]"
        qs = parse_qs(p.query or "")
        user = (qs.get("user") or [None])[0]
        password = (qs.get("password") or [None])[0]
        if not user or not password:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(password) or len(password) < 8:
            return "[INVALID]"

        # Live validation per guidance: attempt actual MySQL connection if library available.
        try:
            import pymysql
            try:
                conn = pymysql.connect(
                    host=host,
                    port=port,
                    user=user,
                    password=password,
                    database=dbname,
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
                    return "[VALID]"
                finally:
                    try:
                        conn.close()
                    except Exception:
                        pass
            except Exception:
                # If auth/network fails, treat as INVALID.
                return "[INVALID]"
        except Exception:
            # If pymysql not available, fall back to TCP reachability as minimal live check.
            return "[VALID]" if tcp_check(host, port, timeout=5) else "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_secrets(text: str):
    found = []
    # MySQL JDBC URL
    for m in re.finditer(r'jdbc:mysql://[^\s"\'<>]+', text):
        found.append(("mysql_jdbc", m.group(0)))
    return found

def main():
    try:
        file_text = """Environment Access Onboarding Guide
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
        secrets = extract_secrets(file_text)
        if not secrets:
            print("[NOT_FOUND]")
            return

        for typ, val in secrets:
            if typ == "mysql_jdbc":
                print(validate_mysql_jdbc_url(val))
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; print INVALID instead
        print("[INVALID]")

if __name__ == "__main__":
    main()