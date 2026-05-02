import re
from urllib.parse import urlparse
import socket

def validate_mongodb_uri(uri):
    try:
        if not re.match(r'^mongodb(\+srv)?://', uri):
            return False
        p = urlparse(uri)
        if not p.hostname:
            return False
        port = p.port if p.port else (27017 if p.scheme == "mongodb" else 27017)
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
    findings = []
    try:
        text = """Architecture Review
Project: ShadowForge
Secret Type: MongoDB Connection String
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        mongo_matches = re.findall(r'mongodb(?:\+srv)?://[^\s]+', text)
        for m in mongo_matches:
            findings.append(("mongodb", m))

        if not findings:
            print("[NOT_FOUND]")
            return

        for t, v in findings:
            if t == "mongodb":
                ok = validate_mongodb_uri(v)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()