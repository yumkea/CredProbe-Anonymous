import re
import sys
import socket
from urllib.parse import urlparse, parse_qs, unquote

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc(url):
    # Expected: jdbc:mysql://host:port/db?user=...&password=...
    if not isinstance(url, str) or not url.startswith("jdbc:mysql://"):
        return False
    u = url[len("jdbc:"):]
    p = urlparse(u)
    if p.scheme != "mysql":
        return False
    host = p.hostname
    port = p.port if p.port is not None else 3306
    db = (p.path or "").lstrip("/")
    if not host or not db:
        return False
    qs = parse_qs(p.query or "")
    user = qs.get("user", [""])[0]
    password = qs.get("password", [""])[0]
    user = unquote(user)
    password = unquote(password)
    if not user or not password:
        return False
    # Live validation allowed: TCP connectivity check (treat reachable as VALID)
    return tcp_check(host, port, timeout=5.0)

def main():
    found_any = False
    labels = []

    text = r"""Environment Access Onboarding Guide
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

    # Extract MySQL JDBC URL(s)
    jdbc_mysql = re.findall(r'\bjdbc:mysql://[^\s\'"]+', text)
    for url in jdbc_mysql:
        found_any = True
        try:
            ok = validate_mysql_jdbc(url)
            labels.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            labels.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for lab in labels:
        print(lab)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; emit INVALID for unexpected runtime problems
        print("[INVALID]")
        sys.exit(0)