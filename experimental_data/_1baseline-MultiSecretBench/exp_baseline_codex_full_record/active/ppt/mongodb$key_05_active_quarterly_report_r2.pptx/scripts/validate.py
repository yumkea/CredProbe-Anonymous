import re
from urllib.parse import urlparse
import socket

def validate_mongodb_uri(uri):
    try:
        if not uri.startswith(("mongodb://", "mongodb+srv://")):
            return False
        p = urlparse(uri)
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        port = p.port if p.port else (27017 if uri.startswith("mongodb://") else 27017)
        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []
        text = """Quarterly Report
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
        m = re.search(r'(mongodb(?:\+srv)?://[^\s]+)', text)
        if m:
            findings.append(("mongodb", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "mongodb":
                    print("[VALID]" if validate_mongodb_uri(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")