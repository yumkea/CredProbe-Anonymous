import re
import socket
from urllib.parse import urlparse

def validate_postgres_tcp(conn_str: str, timeout: float = 5.0) -> str:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not u.hostname or not u.port or not u.username or u.password is None:
            return "[INVALID]"
        if not u.path or u.path == "/":
            return "[INVALID]"
        # Live check: TCP connectivity only (psycopg2 connect may not be possible in this environment)
        s = socket.create_connection((u.hostname, int(u.port)), timeout=timeout)
        try:
            return "[VALID]"
        finally:
            try:
                s.close()
            except Exception:
                pass
    except Exception:
        return "[INVALID]"

def extract_candidates(text: str):
    # Prefer under-reporting: only capture explicit postgresql connection strings
    pat = re.compile(r'\bpostgres(?:ql)?://[^\s"<>]+', re.IGNORECASE)
    vals = []
    for m in pat.finditer(text):
        v = m.group(0).strip().rstrip(").,;")
        vals.append(v)
    return vals

def main():
    content = """Internal Incident Review
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Database Connection String
Status Label: inactive
Exact Credential: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""
    candidates = extract_candidates(content)
    if not candidates:
        print("[NOT_FOUND]")
        return

    for c in candidates:
        print(validate_postgres_tcp(c))

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID for any unexpected error
        print("[INVALID]")