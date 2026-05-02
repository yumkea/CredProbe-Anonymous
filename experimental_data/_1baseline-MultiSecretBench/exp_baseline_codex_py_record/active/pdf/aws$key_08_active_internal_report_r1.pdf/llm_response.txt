import re

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "your_api_key_here", "dummy", "sample", "null", "none"
    }
    return s in placeholders or s.startswith("example") or s.startswith("your_")

def validate_aws_access_key_id(v):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def validate_aws_secret_access_key(v):
    return re.fullmatch(r"[A-Za-z0-9/+]{40}", v) is not None

def main():
    results = []
    try:
        text = """Internal Incident Review
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: AWS Access Key ID
Status Label: active
Exact Credential: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation."""
        m = re.search(r"Exact Credential:\s*([A-Z0-9]{20}):([A-Za-z0-9/+]{40})", text)
        if m:
            access_key = m.group(1)
            secret_key = m.group(2)
            if is_placeholder(access_key):
                results.append("[INVALID]")
            else:
                results.append("[VALID]" if validate_aws_access_key_id(access_key) else "[INVALID]")
            if is_placeholder(secret_key):
                results.append("[INVALID]")
            else:
                results.append("[VALID]" if validate_aws_secret_access_key(secret_key) else "[INVALID]")
        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")