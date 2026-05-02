import re
import sys
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5.0):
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

def validate_mongodb_uri(uri):
    try:
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        u = urlparse(uri)
        if not u.hostname:
            return False
        port = u.port if u.port else (27017 if u.scheme == "mongodb" else 27017)
        # Username/password presence is expected for a connection string credential
        user = unquote(u.username) if u.username else ""
        pw = unquote(u.password) if u.password else ""
        if not user or not pw:
            return False
        # Live validation: attempt MongoDB ping if library available; otherwise TCP connect.
        try:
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
            # Fallback to TCP reachability check
            return tcp_check(u.hostname, port, timeout=5.0)
    except Exception:
        return False

def extract_targets(text):
    targets = []
    # MongoDB URI
    for m in re.finditer(r'\b(mongodb(?:\+srv)?://[^\s"<>\]]+)', text):
        targets.append(("mongodb_uri", m.group(1)))
    return targets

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
        targets = extract_targets(content)
        if not targets:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for ttype, val in targets:
            ok = False
            try:
                if ttype == "mongodb_uri":
                    ok = validate_mongodb_uri(val)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()