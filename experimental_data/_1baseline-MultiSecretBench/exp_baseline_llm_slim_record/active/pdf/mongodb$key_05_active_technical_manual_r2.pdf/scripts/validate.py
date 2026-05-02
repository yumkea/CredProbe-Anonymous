import re
import sys
from urllib.parse import urlparse

def validate_mongodb_uri(uri: str) -> bool:
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not parsed.hostname:
            return False
        if parsed.port is None and parsed.scheme != "mongodb+srv":
            return False
        user = parsed.username
        pwd = parsed.password
        if not user or not pwd:
            return False
        if len(user) < 1 or len(pwd) < 1:
            return False
        if uri.count("@") != 1:
            return False
        if not uri.startswith(parsed.scheme + "://"):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        content = r"""Service Configuration Manual
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: MongoDB Connection String
Status Label: active
Exact Credential: mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""
        found_any = False

        # MongoDB connection strings
        mongo_uris = re.findall(r'\bmongodb(?:\+srv)?:\/\/[^\s"\'<>]+', content)
        # De-duplicate while preserving order
        seen = set()
        mongo_uris_unique = []
        for u in mongo_uris:
            if u not in seen:
                seen.add(u)
                mongo_uris_unique.append(u)

        for uri in mongo_uris_unique:
            found_any = True
            ok = validate_mongodb_uri(uri)
            print("[VALID]" if ok else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")

        return 0
    except Exception:
        # Must not crash; print INVALID for any unexpected error
        try:
            print("[INVALID]")
        except Exception:
            pass
        return 0

if __name__ == "__main__":
    sys.exit(main())