import re
from urllib.parse import urlparse
import socket

def validate_postgres_conn_str(conn):
    try:
        p = urlparse(conn)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.username or not p.password or not p.hostname or not p.path or p.path == "/":
            return False
        port = p.port if p.port else 5432
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
            return True
        except Exception:
            return False
        finally:
            s.close()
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
        findings = []

        m = re.findall(r'(postgresql://[^\s\'"<>]+|postgres://[^\s\'"<>]+)', text, flags=re.IGNORECASE)
        for conn in m:
            findings.append(("postgres", conn))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "postgres":
                print("[VALID]" if validate_postgres_conn_str(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()