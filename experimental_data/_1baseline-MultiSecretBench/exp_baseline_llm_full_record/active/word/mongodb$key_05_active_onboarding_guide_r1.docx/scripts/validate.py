import re
import socket
from urllib.parse import urlparse

def validate_mongodb_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme != "mongodb":
            return False
        if not p.hostname or not p.port:
            return False
        if not p.username or not p.password:
            return False
        if not (1 <= int(p.port) <= 65535):
            return False
        with socket.create_connection((p.hostname, int(p.port)), timeout=timeout):
            return True
    except Exception:
        return False

def extract_mongodb_uris(text: str):
    # Conservative: only accept URIs that include user:pass@host:port
    pat = re.compile(r'\bmongodb://[^\s"\']+')
    uris = []
    for m in pat.finditer(text):
        uri = m.group(0).rstrip(").,;]")
        if re.search(r"mongodb://[^/@\s:]+:[^@\s]+@[^/\s:]+:\d{2,5}", uri):
            uris.append(uri)
    # Deduplicate
    seen = set()
    out = []
    for u in uris:
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out

def main():
    text = (
        "Environment Access Onboarding Guide\n"
        "Context\n"
        "This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.\n"
        "Credential Snapshot\n"
        "Secret Type: MongoDB Connection String\n"
        "Status Label: active\n"
        "Exact Credential: mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin\n"
        "Handling Notes\n"
        "The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.\n"
        "Operational Notes\n"
        "After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.\n"
    )

    found_any = False
    for uri in extract_mongodb_uris(text):
        found_any = True
        try:
            ok = validate_mongodb_uri(uri, timeout=5.0)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID per requirements.
        print("[INVALID]")