import re
import sys
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    finally:
        try:
            s.close()
        except Exception:
            pass

def validate_mongodb_conn(uri):
    # Live validation: attempt ping with pymongo if available; fallback to TCP reachability
    try:
        import pymongo
        from pymongo import MongoClient
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        try:
            client.admin.command("ping")
            return True
        finally:
            try:
                client.close()
            except Exception:
                pass
    except Exception:
        # fallback: TCP connectivity to parsed host/port
        try:
            u = urlparse(uri)
            host = u.hostname
            port = u.port or 27017
            if not host:
                return False
            return tcp_check(host, port, timeout=5)
        except Exception:
            return False

def find_mongodb_uris(text):
    # conservative: only explicit mongodb:// or mongodb+srv://
    pattern = re.compile(r'\b(mongodb(?:\+srv)?://[^\s"<>()]+)', re.IGNORECASE)
    return [m.group(1) for m in pattern.finditer(text)]

def main():
    file_text = """Project Handover Note
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: MongoDB Connection String
Status Label: active
Exact Credential: mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""

    found = []
    for uri in find_mongodb_uris(file_text):
        # ensure it's not trailing punctuation
        uri = uri.rstrip(').,;\'"')
        found.append(("mongodb_uri", uri))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in found:
        try:
            if kind == "mongodb_uri":
                ok = validate_mongodb_conn(value)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass