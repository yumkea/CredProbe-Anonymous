import re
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
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False

        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False

        if not p.hostname:
            return False

        # Basic credential presence check (not placeholder-like)
        user = unquote(p.username) if p.username else ""
        pwd = unquote(p.password) if p.password else ""
        if not user or not pwd:
            return False
        if len(pwd) < 3:
            return False

        # Live validation allowed for MongoDB: do a TCP reachability check to host:port.
        # (Avoids importing pymongo in case not needed, still live network validation.)
        port = p.port if p.port else (27017 if p.scheme == "mongodb" else 27017)
        return tcp_check(p.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    found_any = False
    outputs = []

    content = """Environment Access Onboarding Guide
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

    # Extract explicit MongoDB URI from the provided content (hardcoded string literal source)
    m = re.search(r'\b(mongodb(?:\+srv)?://[^\s<>"\']+)', content)
    if m:
        found_any = True
        uri = m.group(1).strip().rstrip(").,;")
        try:
            ok = validate_mongodb_uri(uri)
            outputs.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; if something unexpected happens, mark as invalid for any implied detection
        print("[INVALID]")