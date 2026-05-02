import re
from urllib.parse import urlparse
import socket

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        if p.scheme == "mongodb":
            port = p.port if p.port else 27017
            try:
                s = socket.create_connection((p.hostname, port), timeout=5)
                s.close()
                return True
            except Exception:
                return False
        return True
    except Exception:
        return False

def main():
    try:
        content = """Architecture Review
Project: ShadowForge
Secret Type: MongoDB Connection String
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        findings = re.findall(r'mongodb(?:\+srv)?:\/\/[^\s\'"<>]+', content)
        if not findings:
            print("[NOT_FOUND]")
            return

        for f in findings:
            if validate_mongodb_uri(f):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()