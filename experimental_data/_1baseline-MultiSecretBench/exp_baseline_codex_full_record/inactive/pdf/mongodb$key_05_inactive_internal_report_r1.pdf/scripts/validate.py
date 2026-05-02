import re
import sys

def validate_mongodb_uri(uri):
    pattern = re.compile(
        r"^mongodb(?:\+srv)?://"
        r"[^:\s/]+:[^@\s/]+@"
        r"[^:\s/]+(?::\d{1,5})?"
        r"(?:/[^?\s]*)?"
        r"(?:\?[^#\s]*)?$"
    )
    if not pattern.match(uri):
        return False
    if "changeme" in uri.lower() or "your_" in uri.lower() or "example" in uri.lower():
        return False
    return True

if __name__ == "__main__":
    try:
        content = """Internal Incident Review
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: MongoDB Connection String
Status Label: inactive
Exact Credential: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation."""
        found = re.findall(r"mongodb(?:\+srv)?://[^\s\"'<>]+", content)
        if not found:
            print("[NOT_FOUND]")
            sys.exit(0)
        for uri in found:
            if validate_mongodb_uri(uri):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")