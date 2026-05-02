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
        if not isinstance(uri, str) or not uri.startswith(("mongodb://", "mongodb+srv://")):
            return False
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not u.hostname:
            return False
        if u.scheme == "mongodb":
            port = u.port if u.port else 27017
            if port <= 0 or port > 65535:
                return False
            return tcp_check(u.hostname, port, timeout=5)
        else:
            # mongodb+srv:// requires DNS SRV lookup; do a minimal hostname format check
            return bool(re.fullmatch(r"[A-Za-z0-9.-]+", u.hostname))
    except Exception:
        return False

def main():
    findings = []
    text = """Service Configuration Manual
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
    # Detect MongoDB connection strings
    for m in re.finditer(r"\bmongodb(?:\+srv)?://[^\s'\"<>]+", text):
        uri = m.group(0).rstrip(").,;")
        findings.append(("mongodb_uri", uri))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")