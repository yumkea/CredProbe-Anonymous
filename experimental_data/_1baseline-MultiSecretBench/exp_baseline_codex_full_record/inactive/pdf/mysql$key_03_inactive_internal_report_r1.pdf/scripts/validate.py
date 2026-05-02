import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc(jdbc_url):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        core = jdbc_url[len("jdbc:"):]
        parsed = urlparse(core)
        if parsed.scheme != "mysql":
            return False
        host = parsed.hostname
        port = parsed.port or 3306
        path = parsed.path or ""
        qs = parse_qs(parsed.query or "")
        user = (qs.get("user") or [""])[0]
        password = (qs.get("password") or [""])[0]
        dbname = path.lstrip("/")
        if not host or not dbname or not user or not password:
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((host, port))
        finally:
            s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []
        content = """Internal Incident Review
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: MySQL JDBC URL
Status Label: inactive
Exact Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""
        m = re.search(r'jdbc:mysql://[^\s]+', content)
        if m:
            findings.append(("mysql_jdbc", m.group(0)))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "mysql_jdbc":
                    ok = validate_mysql_jdbc(value)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")