import re
import sys
from urllib.parse import urlparse, parse_qs

def validate_mongodb_uri(uri: str) -> bool:
    try:
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        p = urlparse(uri)
        if not p.scheme.startswith("mongodb"):
            return False
        if not p.hostname:
            return False
        if p.port is None:
            return False
        if not p.username or not p.password:
            return False
        if p.port < 1 or p.port > 65535:
            return False
        q = parse_qs(p.query)
        if "authSource" in q and not q["authSource"][0]:
            return False
        return True
    except Exception:
        return False

def main():
    try:
        text = """Service Configuration Manual
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: MongoDB Connection String
Status Label: inactive
Exact Credential: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation."""
        pattern = r'mongodb(?:\+srv)?:\/\/[^\s\'"]+'
        matches = re.findall(pattern, text)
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
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)