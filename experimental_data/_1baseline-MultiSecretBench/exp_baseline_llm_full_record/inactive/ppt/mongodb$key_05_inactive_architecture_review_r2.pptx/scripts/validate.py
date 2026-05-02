import re
import sys
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        host = p.hostname
        port = p.port or (27017 if p.scheme == "mongodb" else 27017)
        user = p.username
        pwd = p.password
        if not host or not user or pwd is None:
            return False
        # Basic sanity: ensure percent-decoding doesn't break to empty
        if unquote(user).strip() == "" or unquote(pwd).strip() == "":
            return False
        # Live validation per spec: TCP connectivity check is not specified for MongoDB;
        # must actually connect and ping. Use pymongo if available.
        try:
            import pymongo
            from pymongo import MongoClient
            client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
            client.admin.command("ping")
            return True
        except Exception:
            # If auth fails or unreachable, mark INVALID.
            return False
    except Exception:
        return False

def extract_mongodb_uris(text):
    # Avoid overmatching trailing punctuation/newlines.
    pattern = re.compile(r'\bmongodb(?:\+srv)?://[^\s"\'<>]+', re.IGNORECASE)
    uris = pattern.findall(text)
    cleaned = []
    for u in uris:
        u = u.strip().rstrip(").,;]")
        cleaned.append(u)
    # dedupe preserving order
    seen = set()
    out = []
    for u in cleaned:
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out

def main():
    try:
        content = """Architecture Review
Project: ShadowForge
Secret Type: MongoDB Connection String
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        uris = extract_mongodb_uris(content)

        if not uris:
            print("[NOT_FOUND]")
            return

        for uri in uris:
            ok = validate_mongodb_uri(uri)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Never crash; pipeline will label ERROR on non-zero.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)