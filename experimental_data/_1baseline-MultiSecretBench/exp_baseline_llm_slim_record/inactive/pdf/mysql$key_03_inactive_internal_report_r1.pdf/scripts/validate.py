import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5.0):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    except Exception:
        return False
    finally:
        try:
            s.close()
        except Exception:
            pass

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        u = urlparse(jdbc_url[len("jdbc:"):])
        if u.scheme != "mysql" or not u.hostname:
            return False
        port = u.port or 3306
        qs = parse_qs(u.query)
        user = (qs.get("user", [""])[0] or "").strip()
        password = (qs.get("password", [""])[0] or "").strip()
        if not user or not password:
            return False

        # Live validation: attempt TCP connect to MySQL port (no write operations).
        return tcp_check(u.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def main():
    try:
        content = r"""Internal Incident Review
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

        found = []

        # Extract explicit credential line
        m = re.search(r'Exact Credential:\s*(jdbc:mysql://\S+)', content)
        if m:
            found.append(("mysql_jdbc", m.group(1).strip()))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            try:
                if kind == "mysql_jdbc":
                    ok = validate_mysql_jdbc_url(val)
                else:
                    ok = False
                print("[VALID]" if ok else "[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        # Must not crash; ensure exit code 0.
        print("[INVALID]")

if __name__ == "__main__":
    main()