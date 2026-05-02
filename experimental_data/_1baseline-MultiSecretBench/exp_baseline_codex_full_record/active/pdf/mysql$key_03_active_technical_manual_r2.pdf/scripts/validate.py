import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        core = jdbc_url[len("jdbc:"):]  # mysql://...
        parsed = urlparse(core)
        if parsed.scheme != "mysql":
            return False
        host = parsed.hostname
        port = parsed.port or 3306
        query = parse_qs(parsed.query)
        user = (query.get("user") or [""])[0]
        password = (query.get("password") or [""])[0]
        dbname = (parsed.path or "").lstrip("/")
        if not host or not dbname or not user or not password:
            return False
        sock = socket.create_connection((host, port), timeout=5)
        sock.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        text = """Service Configuration Manual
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
appearing in isolation."""
        pattern = r'jdbc:mysql://[^\s\'"]+'
        found = re.findall(pattern, text)
        if not found:
            print("[NOT_FOUND]")
        else:
            for item in found:
                ok = validate_mysql_jdbc_url(item)
                print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")