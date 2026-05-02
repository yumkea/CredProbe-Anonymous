import re
import sys
from urllib.parse import urlparse, parse_qs

def validate_mongodb_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        from pymongo import MongoClient
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not u.hostname:
            return False
        port = u.port or (27017 if u.scheme == "mongodb" else 27017)
        username = u.username
        password = u.password
        dbname = (u.path or "").lstrip("/") or None
        qs = parse_qs(u.query or "")
        auth_source = (qs.get("authSource", [None])[0]) or None

        client = MongoClient(
            uri,
            serverSelectionTimeoutMS=int(timeout * 1000),
            connectTimeoutMS=int(timeout * 1000),
            socketTimeoutMS=int(timeout * 1000),
        )
        client.admin.command("ping")
        return True
    except Exception:
        return False

def main():
    try:
        content = """Service Configuration Manual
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
        found = []

        # MongoDB connection string detection (prefer under-reporting)
        mongo_re = re.compile(r"\bmongodb(?:\+srv)?://[^\s\"'<>]+", re.IGNORECASE)
        for m in mongo_re.finditer(content):
            uri = m.group(0).rstrip(").,;")
            # Avoid matching obviously truncated URIs
            if uri.count("://") != 1:
                continue
            found.append(("mongodb_uri", uri))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        # Validate each found item; print exactly one label per found item
        for kind, value in found:
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(value, timeout=5.0)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")

    except Exception:
        # Must not crash; emit INVALID for any unexpected script error
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()