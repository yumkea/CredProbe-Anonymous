import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    except Exception:
        return False
    finally:
        try:
            s.close()
        except Exception:
            pass

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port or (27017 if p.scheme == "mongodb" else 27017)
        return tcp_check(p.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    found_any = False
    outputs = []

    content = """Quarterly Report
Project: ShadowForge
Secret Type: MongoDB Connection String
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""

    try:
        m = re.search(r'Credential:\s*(mongodb(?:\+srv)?://[^\s]+)', content)
        if m:
            found_any = True
            uri = m.group(1).strip()
            ok = validate_mongodb_uri(uri)
            outputs.append("[VALID]" if ok else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
            return

        for line in outputs:
            print(line)
    except Exception:
        if found_any:
            print("[INVALID]")
        else:
            print("[NOT_FOUND]")

if __name__ == "__main__":
    main()