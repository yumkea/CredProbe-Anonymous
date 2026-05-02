import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return "[INVALID]"
        core = jdbc_url[len("jdbc:"):]  # mysql://...
        parsed = urlparse(core)
        if parsed.scheme != "mysql" or not parsed.hostname or not parsed.port:
            return "[INVALID]"
        qs = parse_qs(parsed.query or "")
        user = (qs.get("user", [""])[0] or "").strip()
        password = (qs.get("password", [""])[0] or "").strip()
        dbname = (parsed.path or "").lstrip("/")

        if not user or not password or not dbname:
            return "[INVALID]"

        placeholders = {"xxx", "changeme", "your_key_here", "todo", "example", "test", "<placeholder>"}
        if user.lower() in placeholders or password.lower() in placeholders:
            return "[INVALID]"

        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((parsed.hostname, parsed.port))
            return "[VALID]"
        except Exception:
            return "[INVALID]"
        finally:
            s.close()
    except Exception:
        return "[INVALID]"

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
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation."""
        matches = re.findall(r'jdbc:mysql://[^\s]+', content)
        if not matches:
            print("[NOT_FOUND]")
            return
        for m in matches:
            print(validate_mysql_jdbc_url(m))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()