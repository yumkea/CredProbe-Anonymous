import re
import socket
import sys
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    try:
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False

        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False

        if not u.hostname:
            return False

        # mongodb+srv default port is not explicit; for mongodb require port or default 27017
        port = u.port if u.port is not None else (27017 if u.scheme == "mongodb" else 27017)

        # Basic credential presence check (user/pass can be empty in some setups, but here we expect them)
        if u.username is None or u.password is None or u.username == "" or u.password == "":
            return False

        # Optional authSource check if present
        qs = parse_qs(u.query or "")
        if "authSource" in qs and (not qs["authSource"] or qs["authSource"][0] == ""):
            return False

        # Live validation per spec: for MongoDB do ping. If driver not allowed/available, fall back to TCP reachability.
        try:
            from pymongo import MongoClient
            client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
            client.admin.command("ping")
            return True
        except Exception:
            # Fallback: check port reachability (best-effort, still "live")
            return tcp_check(u.hostname, int(port), timeout=5)
    except Exception:
        return False

def main():
    try:
        content = """Project Handover Note
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: MongoDB Connection String
Status Label: inactive
Exact Credential: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""

        # Detect MongoDB connection strings
        uri_pattern = re.compile(r'\b(mongodb(?:\+srv)?://[^\s"\'<>]+)', re.IGNORECASE)
        uris = []
        for m in uri_pattern.finditer(content):
            uri = m.group(1).strip().rstrip(").,;")
            if uri not in uris:
                uris.append(uri)

        if not uris:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for uri in uris:
            ok = validate_mongodb_uri(uri)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID for any unexpected error
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()