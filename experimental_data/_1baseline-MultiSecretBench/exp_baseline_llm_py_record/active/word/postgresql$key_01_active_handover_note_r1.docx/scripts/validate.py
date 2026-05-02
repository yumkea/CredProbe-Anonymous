import re
import socket
from urllib.parse import urlparse

def validate_postgres_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(uri)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.port or not u.username or u.password is None:
            return False
        # Live validation via TCP reachability (no psycopg2 network auth to avoid dependency issues)
        with socket.create_connection((u.hostname, int(u.port)), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    found = []

    text = """Project Handover Note
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Database Connection String
Status Label: active
Exact Credential: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""

    m = re.search(r'\bpostgresql://[^\s<>"\']+', text)
    if m:
        found.append(("postgres_uri", m.group(0)))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        try:
            if kind == "postgres_uri":
                ok = validate_postgres_uri(val, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")