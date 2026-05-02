import re
import socket
import sys
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc(jdbc_url):
    # jdbc:mysql://host:port/db?user=...&password=...
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    url = jdbc_url[len("jdbc:"):]  # mysql://...
    u = urlparse(url)
    if u.scheme != "mysql" or not u.hostname:
        return False
    port = u.port or 3306
    qs = parse_qs(u.query or "")
    user = (qs.get("user") or [""])[0]
    password = (qs.get("password") or [""])[0]
    if not user or not password:
        return False

    # Live validation: TCP connectivity check to MySQL host:port
    return tcp_check(u.hostname, int(port), timeout=5)

def main():
    found = []
    text = r"""Environment Access Onboarding Guide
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
        m = re.search(r"\bjdbc:mysql://[^\s]+", text)
        if m:
            jdbc = m.group(0).strip()
            found.append(("mysql_jdbc", jdbc))
    except Exception:
        pass

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in found:
        try:
            if kind == "mysql_jdbc":
                ok = validate_mysql_jdbc(value)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for unexpected top-level issues.
        sys.stdout.write("[INVALID]\n")