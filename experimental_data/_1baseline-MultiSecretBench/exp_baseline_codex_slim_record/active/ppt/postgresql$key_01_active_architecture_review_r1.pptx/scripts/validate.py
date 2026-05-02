import re
from urllib.parse import urlparse
import socket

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
            s.connect((p.hostname, int(p.port)))
            return True
        except Exception:
            return False
        finally:
            s.close()
    except Exception:
        return False

def main():
    try:
        content = """Architecture Review
Project: ShadowForge
Secret Type: Database Connection String
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        findings = []
        for m in re.finditer(r'postgres(?:ql)?://[^\s\'"]+', content, flags=re.IGNORECASE):
            findings.append(("postgres", m.group(0)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "postgres":
                ok = validate_postgres_conn(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()