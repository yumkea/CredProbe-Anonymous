import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not p.hostname or not p.username or p.password is None:
            return "[INVALID]"
        port = p.port if p.port else 5432
        dbname = p.path.lstrip("/")
        if not dbname:
            return "[INVALID]"
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
        except Exception:
            return "[INVALID]"
        finally:
            try:
                s.close()
            except Exception:
                pass
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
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
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation."""
        pattern = r'postgres(?:ql)?://[^\s\'"<>]+'
        found = re.findall(pattern, text, flags=re.IGNORECASE)

        if not found:
            print("[NOT_FOUND]")
            return

        for conn in found:
            print(validate_postgres_conn(conn))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()