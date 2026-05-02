import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

def tcp_connect(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        url = jdbc_url[len("jdbc:"):]
        u = urlparse(url)
        if u.scheme != "mysql":
            return False
        host = u.hostname
        port = u.port or 3306
        qs = parse_qs(u.query or "")
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        user = unquote(user)
        password = unquote(password)
        if not host or not user or not password:
            return False
        if len(user) < 1 or len(password) < 1:
            return False
        return tcp_connect(host, port, timeout=5.0)
    except Exception:
        return False

def main():
    try:
        text = """Environment Access Onboarding Guide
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
        found_any = False
        printed = 0

        # Detect MySQL JDBC URL
        m = re.search(r'\bjdbc:mysql://[^\s"\'<>]+', text)
        if m:
            found_any = True
            jdbc = m.group(0).strip()
            ok = validate_mysql_jdbc_url(jdbc)
            print("[VALID]" if ok else "[INVALID]")
            printed += 1

        if not found_any or printed == 0:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()