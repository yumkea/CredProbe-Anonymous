import re
from urllib.parse import urlparse
import socket

def validate_mongodb_uri(uri):
    try:
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        p = urlparse(uri)
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if p.username.strip() == "" or p.password.strip() == "":
            return False
        host = p.hostname
        port = p.port if p.port else (27017 if uri.startswith("mongodb://") else 27017)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((host, port))
            return True
        except Exception:
            return False
        finally:
            s.close()
    except Exception:
        return False

def main():
    try:
        findings = []
        text = """Quarterly Report
Project: ShadowForge
Secret Type: MongoDB Connection String
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        mongo_pattern = r'mongodb(?:\+srv)?://[^\s\'"]+'
        for m in re.finditer(mongo_pattern, text):
            findings.append(("mongodb", m.group(0)))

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