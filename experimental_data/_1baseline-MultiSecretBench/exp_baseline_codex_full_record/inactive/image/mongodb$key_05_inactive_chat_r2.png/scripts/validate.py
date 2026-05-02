import re
from urllib.parse import urlparse

def validate_mongodb_uri(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if p.scheme == "mongodb" and p.port is None:
            return False
        return True
    except Exception:
        return False

def main():
    try:
        text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
        pattern = re.compile(r'mongodb(?:\+srv)?://[^\s\'"<>]+', re.IGNORECASE)
        matches = pattern.findall(text)

        if not matches:
            print("[NOT_FOUND]")
            return

        for m in matches:
            if validate_mongodb_uri(m):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()