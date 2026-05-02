import re
import sys
from urllib.parse import urlparse, unquote

def validate_mongodb_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        import pymongo
    except Exception:
        return False
    try:
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=int(timeout * 1000), connectTimeoutMS=int(timeout * 1000))
        client.admin.command("ping")
        try:
            client.close()
        except Exception:
            pass
        return True
    except Exception:
        try:
            try:
                client.close()
            except Exception:
                pass
        except Exception:
            pass
        return False

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "example", "sample", "test", "<placeholder>", "placeholder", "xxx", "xxxx"
    ]
    return any(p in v for p in placeholders)

def extract_mongodb_uris(text: str):
    uris = []
    # Conservative: only grab mongodb://... up to whitespace
    for m in re.finditer(r'\bmongodb(?:\+srv)?://[^\s<>"\']+', text):
        uris.append(m.group(0).strip().rstrip(").,;"))
    # De-dup preserving order
    seen = set()
    out = []
    for u in uris:
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out

def main():
    text = """Internal Incident Review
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
    findings = []

    mongo_uris = extract_mongodb_uris(text)
    for uri in mongo_uris:
        # Basic sanity parse
        try:
            p = urlparse(uri)
            if p.scheme not in ("mongodb", "mongodb+srv"):
                continue
            if not p.hostname:
                findings.append(("mongodb_uri", uri, False))
                continue
            user = unquote(p.username) if p.username else ""
            pwd = unquote(p.password) if p.password else ""
            if not user or not pwd or is_placeholder(pwd):
                findings.append(("mongodb_uri", uri, False))
                continue
            findings.append(("mongodb_uri", uri, None))
        except Exception:
            findings.append(("mongodb_uri", uri, False))

    if not findings:
        print("[NOT_FOUND]")
        return

    for typ, val, preset in findings:
        if preset is False:
            print("[INVALID]")
            continue
        ok = False
        try:
            if typ == "mongodb_uri":
                ok = validate_mongodb_uri(val, timeout=5.0)
            else:
                ok = False
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; conservative output for unexpected failure
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)