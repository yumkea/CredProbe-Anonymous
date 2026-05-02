import re
import socket
from urllib.parse import urlparse

def check_postgres_conn(uri: str) -> str:
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not p.username or not p.password or not p.hostname or not p.path or p.path == "/":
            return "[INVALID]"
        port = p.port or 5432
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
            return "[VALID]"
        except Exception:
            return "[INVALID]"
        finally:
            try:
                s.close()
            except Exception:
                pass
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = []

        text = 'postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb'
        if re.search(r'postgres(?:ql)?://[^:\s]+:[^@\s]+@[^/\s:]+:\d+/\S+', text):
            findings.append(check_postgres_conn(text))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for r in findings:
                if r in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                    print(r)
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")