import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc(jdbc_url):
    # Expect: jdbc:mysql://host:port/db?user=...&password=...
    m = re.match(r'^\s*jdbc:(mysql://.+)\s*$', jdbc_url, re.IGNORECASE)
    if not m:
        return False
    inner = m.group(1)
    try:
        u = urlparse(inner)
        if u.scheme.lower() != "mysql":
            return False
        if not u.hostname:
            return False
        port = u.port or 3306
        dbname = (u.path or "").lstrip("/")
        if not dbname:
            return False
        qs = parse_qs(u.query, keep_blank_values=True)
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        user = unquote(user)
        password = unquote(password)
        if not user or not password:
            return False

        # Live-ish validation per spec: TCP connectivity check not auth.
        return tcp_check(u.hostname, int(port), timeout=5)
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

    # Extract exact JDBC credential
    m = re.search(r'Exact Credential:\s*(jdbc:mysql://[^\s]+)', text, re.IGNORECASE)
    if m:
        found.append(("mysql_jdbc", m.group(1).strip()))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "mysql_jdbc":
                ok = validate_mysql_jdbc(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; output INVALID on any unexpected exception.
        print("[INVALID]")