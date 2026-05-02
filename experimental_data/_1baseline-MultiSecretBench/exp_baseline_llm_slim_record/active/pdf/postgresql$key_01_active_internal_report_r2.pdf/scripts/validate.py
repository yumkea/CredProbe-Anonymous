import re
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname:
            return False
        host = p.hostname
        port = p.port or 5432
        user = unquote(p.username or "")
        pwd = unquote(p.password or "")
        dbname = (p.path or "").lstrip("/")
        if not user or not pwd or not dbname:
            return False
        s = socket.create_connection((host, port), timeout=timeout)
        try:
            s.settimeout(timeout)
            return True
        finally:
            try:
                s.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    try:
        content = """Internal Incident Review
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Database Connection String
Status Label: active
Exact Credential: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""
        found = []

        for m in re.finditer(r'\bpostgres(?:ql)?://[^\s<>"\')]+', content, re.IGNORECASE):
            found.append(m.group(0))

        if not found:
            print("[NOT_FOUND]")
            return

        for uri in found:
            ok = validate_postgres_uri(uri, timeout=5.0)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()