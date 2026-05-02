import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

def validate_mongodb_uri(uri: str) -> bool:
    try:
        if not uri.startswith(("mongodb://", "mongodb+srv://")):
            return False

        parsed = urlparse(uri)
        if not parsed.scheme or not parsed.netloc:
            return False

        host = parsed.hostname
        port = parsed.port or (27017 if parsed.scheme == "mongodb" else 27017)
        username = unquote(parsed.username) if parsed.username is not None else None
        password = unquote(parsed.password) if parsed.password is not None else None

        if not host or username is None or password is None:
            return False
        if len(username.strip()) == 0 or len(password.strip()) == 0:
            return False

        q = parse_qs(parsed.query or "")
        auth_source = q.get("authSource", ["admin"])[0]

        s = socket.create_connection((host, port), timeout=5)
        s.close()

        try:
            from pymongo import MongoClient
            client = MongoClient(
                uri,
                serverSelectionTimeoutMS=5000,
                connectTimeoutMS=5000,
                socketTimeoutMS=5000,
                tls=False
            )
            client.admin.command("ping")
            return True
        except Exception:
            return False
    except Exception:
        return False

def main():
    try:
        content = """Environment Access Onboarding Guide
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: MongoDB Connection String
Status Label: active
Exact Credential: mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation."""
        found = re.findall(r'mongodb(?:\+srv)?://[^\s\'"]+', content)
        if not found:
            print("[NOT_FOUND]")
            return

        for uri in found:
            if validate_mongodb_uri(uri):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()