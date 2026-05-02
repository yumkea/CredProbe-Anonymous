import re
from urllib.parse import urlparse
import socket

def validate_postgres_conn(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.port or not p.username or p.password is None or not p.path or p.path == "/":
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, p.port))
        except Exception:
            return False
        finally:
            try:
                s.close()
            except Exception:
                pass
        return True
    except Exception:
        return False

def main():
    try:
        text = """Architecture Review
Project: ShadowForge
Secret Type: Database Connection String
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        found = []

        pg_matches = re.findall(r'postgres(?:ql)?://[^\s\'"]+', text, flags=re.IGNORECASE)
        for m in pg_matches:
            found.append(("postgres", m.strip()))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            try:
                if typ == "postgres":
                    print("[VALID]" if validate_postgres_conn(val) else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()