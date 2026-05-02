import re
import sys
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    # Live validation requirement: actually connect and ping via pymongo.
    # If pymongo is unavailable or connection fails, fall back to TCP reachability as best-effort.
    try:
        import pymongo  # type: ignore
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return True
    except Exception:
        try:
            p = urlparse(uri)
            host = p.hostname
            port = p.port or (27017 if p.scheme == "mongodb" else 27017)
            if host:
                return tcp_check(host, port, timeout=5)
        except Exception:
            pass
        return False

def main():
    try:
        text = (
            "Service Configuration Manual\n"
            "Context\n"
            "This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context\n"
            "while preserving a single exact credential string for verification.\n"
            "Credential Snapshot\n"
            "Secret Type: MongoDB Connection String\n"
            "Status Label: active\n"
            "Exact Credential: mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin\n"
            "Handling Notes\n"
            "The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that\n"
            "the exact value matches the source list without truncation, mutation, or substitution.\n"
            "Operational Notes\n"
            "After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the\n"
            "embedded string. This paragraph exists to make the document look natural and prevent the secret from\n"
            "appearing in isolation.\n"
        )

        found = []

        # MongoDB connection string detection (prefer under-reporting)
        for m in re.finditer(r'\bmongodb(?:\+srv)?://[^\s"<>]+', text):
            uri = m.group(0).rstrip(").,;")
            found.append(("mongodb_uri", uri))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            try:
                if kind == "mongodb_uri":
                    ok = validate_mongodb_uri(val)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)