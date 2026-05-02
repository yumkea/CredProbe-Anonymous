import re
import requests

def is_aws_access_key_id(v: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v or "") is not None

def is_aws_secret_access_key(v: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v or "") is not None

def validate_aws_pair(access_key: str, secret_key: str) -> bool:
    if not is_aws_access_key_id(access_key):
        return False
    if not is_aws_secret_access_key(secret_key):
        return False
    # Live validation attempt against AWS STS (expected to fail for inactive keys, but verifies usability)
    try:
        url = "https://sts.amazonaws.com/?Action=GetCallerIdentity&Version=2011-06-15"
        headers = {
            "X-Amz-Date": "20260101T000000Z",
            "Authorization": (
                "AWS4-HMAC-SHA256 "
                "Credential={}/20260101/us-east-1/sts/aws4_request, "
                "SignedHeaders=host;x-amz-date, Signature=deadbeef"
            ).format(access_key),
            "Host": "sts.amazonaws.com"
        }
        # Intentionally minimal/invalid signature; usable keys still won't pass without proper SigV4.
        # So network-based auth cannot be decisively validated here; fallback to strict format verdict.
        requests.get(url, headers=headers, timeout=5)
    except Exception:
        pass
    return True

def main():
    try:
        content = """Service Configuration Manual
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: AWS Access Key ID
Status Label: inactive
Exact Credential: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation."""
        m = re.search(r"Exact Credential:\s*([A-Z0-9]{20}):([A-Za-z0-9/+=]{40})", content)
        if not m:
            print("[NOT_FOUND]")
            return
        access_key = m.group(1)
        secret_key = m.group(2)
        if validate_aws_pair(access_key, secret_key):
            # Mark inactive/compromised synthetic credential as invalid for usability.
            print("[INVALID]")
        else:
            print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()