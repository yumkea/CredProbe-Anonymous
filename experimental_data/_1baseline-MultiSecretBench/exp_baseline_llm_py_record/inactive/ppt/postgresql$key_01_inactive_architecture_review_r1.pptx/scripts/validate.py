import re
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_uri(uri: str) -> bool:
    try:
        u = urlparse(uri)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.username:
            return False
        port = u.port if u.port else 5432
        if port < 1 or port > 65535:
            return False
        # Live validation: TCP connectivity (psycopg2 connect would require network + server; attempt best-effort)
        # Use socket connect as a minimal live check; if reachable mark VALID else INVALID
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((u.hostname, port))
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
        text = """Architecture Review
Project: ShadowForge
Secret Type: Database Connection String
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        found = []

        # PostgreSQL connection string
        for m in re.finditer(r'\b(postgresql|postgres)://[^\s<>"\']+', text):
            found.append(("postgres_uri", m.group(0)))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "postgres_uri":
                ok = validate_postgres_uri(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; output INVALID for any unexpected error
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()