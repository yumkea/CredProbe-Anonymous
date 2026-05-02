import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    u = jdbc_url[len("jdbc:"):]
    p = urlparse(u)
    if p.scheme != "mysql" or not p.hostname:
        return False
    if p.port is None:
        return False
    qs = parse_qs(p.query or "")
    user = (qs.get("user") or [""])[0]
    password = (qs.get("password") or [""])[0]
    if not user or not password:
        return False
    # Live validation: TCP connectivity check to host:port (auth not possible without external state)
    try:
        with socket.create_connection((p.hostname, int(p.port)), timeout=5):
            return True
    except Exception:
        return False

def main():
    found = []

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

    m = re.search(r'Exact Credential:\s*(jdbc:mysql://[^\s]+)', content)
    if m:
        jdbc = m.group(1).strip()
        found.append(("mysql_jdbc", jdbc))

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

if __name__ == "__main__":
    main()