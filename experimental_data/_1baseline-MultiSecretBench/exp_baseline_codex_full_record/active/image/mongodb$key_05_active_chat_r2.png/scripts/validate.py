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
        if p.username is None or p.password is None:
            return False
        if len(p.username) == 0 or len(p.password) == 0:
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
    try:
        content = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
        found = re.findall(r'mongodb(?:\+srv)?://[^\s\'"]+', content)
        if not found:
            print("[NOT_FOUND]")
            return
        for uri in found:
            print("[VALID]" if validate_mongodb_uri(uri) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()