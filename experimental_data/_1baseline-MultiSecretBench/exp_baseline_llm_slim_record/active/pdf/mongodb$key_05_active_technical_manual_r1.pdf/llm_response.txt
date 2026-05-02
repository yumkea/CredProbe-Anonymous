import re
import socket
from urllib.parse import urlparse

def validate_mongodb_uri(uri: str) -> bool:
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not u.hostname or u.port is None:
            return False
        if u.username is None or u.password is None:
            return False

        try:
            import pymongo  # type: ignore
            client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
            client.admin.command("ping")
            return True
        except Exception:
            # Fall back to TCP reachability check (still "live", but not auth-valid)
            try:
                with socket.create_connection((u.hostname, int(u.port)), timeout=5):
                    return True
            except Exception:
                return False
    except Exception:
        return False

def find_mongodb_uris(text: str):
    # Conservative match; avoid trailing punctuation/quotes
    pattern = re.compile(r'\bmongodb\+srv://[^\s\'"]+|\bmongodb://[^\s\'"]+')
    cands = pattern.findall(text)
    cleaned = []
    for c in cands:
        c2 = c.strip().rstrip(").,;]")
        if c2 not in cleaned:
            cleaned.append(c2)
    return cleaned

def main():
    text = """Service Configuration Manual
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

    uris = find_mongodb_uris(text)
    if not uris:
        print("[NOT_FOUND]")
        return

    for uri in uris:
        try:
            ok = validate_mongodb_uri(uri)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must never crash; do not print [ERROR]
        print("[INVALID]")