import re
import sys
from urllib.parse import urlparse

def validate_mongodb_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        import pymongo
        from pymongo.errors import OperationFailure, ConfigurationError, ServerSelectionTimeoutError, PyMongoError

        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not u.hostname or not u.port:
            return False

        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=int(timeout * 1000), connectTimeoutMS=int(timeout * 1000))
        try:
            client.admin.command("ping")
            return True
        except OperationFailure:
            return False
        except (ConfigurationError, ServerSelectionTimeoutError, PyMongoError):
            return False
        finally:
            try:
                client.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    try:
        text = """Internal Incident Review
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
appearing in isolation.
"""

        findings = []

        for m in re.finditer(r'\bmongodb(?:\+srv)?://[^\s<>"\']+', text, flags=re.IGNORECASE):
            uri = m.group(0).strip().rstrip(").,;]")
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

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()