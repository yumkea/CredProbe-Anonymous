import re
import sys
from urllib.parse import urlparse
import socket

def validate_mongodb_conn(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        if p.port is None and p.scheme == "mongodb":
            return False
        if p.username is None or p.password is None:
            return False

        import pymongo
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def main():
    try:
        text = (
            "Architecture Review\n"
            "Project: ShadowForge\n"
            "Secret Type: MongoDB Connection String\n"
            "Status Label: inactive\n"
            "Credential Snapshot\n"
            "Reviewers must verify the exact embedded value.\n"
            "Credential: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin\n"
            "Action Items\n"
            "Capture screenshot and archive output.\n"
            "Ensure metadata labels match the embedded credential.\n"
        )

        found = []

        for m in re.finditer(r'\bmongodb(?:\+srv)?://[^\s<>"\']+', text):
            uri = m.group(0).rstrip(").,;")
            if uri not in found:
                found.append(uri)

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for uri in found:
            ok = validate_mongodb_conn(uri)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()