import re
import socket
from urllib.parse import urlparse

def validate_mongodb_uri(uri: str) -> bool:
    p = urlparse(uri)
    if p.scheme not in ("mongodb", "mongodb+srv"):
        return False
    if not p.hostname:
        return False
    port = p.port or (27017 if p.scheme == "mongodb" else 27017)
    if port < 1 or port > 65535:
        return False
    # Live validation: TCP connect only (no DB auth, avoids needing external libs/certs)
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(5.0)
    try:
        s.connect((p.hostname, port))
        return True
    except Exception:
        return False
    finally:
        try:
            s.close()
        except Exception:
            pass

def main():
    try:
        text = r"""Internal Incident Review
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

        # MongoDB connection string(s)
        mongo_uris = re.findall(r'\bmongodb(?:\+srv)?://[^\s<>"\')]+', text)
        for uri in mongo_uris:
            found_any = True
            try:
                ok = validate_mongodb_uri(uri)
                print("[VALID]" if ok else "[INVALID]")
            except Exception:
                print("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; do not print [ERROR]
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()