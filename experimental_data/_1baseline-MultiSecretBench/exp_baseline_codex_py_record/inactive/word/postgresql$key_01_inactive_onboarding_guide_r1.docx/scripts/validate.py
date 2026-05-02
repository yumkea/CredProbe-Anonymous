import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.port or not p.username or p.password is None or not p.path or p.path == "/":
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, p.port))
            return True
        except Exception:
            return False
        finally:
            s.close()
    except Exception:
        return False

def main():
    try:
        text = """Environment Access Onboarding Guide
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Database Connection String
Status Label: inactive
Exact Credential: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation."""
        pattern = r'postgres(?:ql)?://[^\s\'"]+'
        found = re.findall(pattern, text, flags=re.IGNORECASE)

        if not found:
            print("[NOT_FOUND]")
            return

        for c in found:
            ok = validate_postgres_conn(c)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()