import re
import base64
import json
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "xxxx", "example", "sample", "<placeholder>", "placeholder",
        "test", "dummy", "redacted"
    ]
    if v in placeholders:
        return True
    if "your" in v and "key" in v:
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    # AWS secret access keys are base64-ish: A-Z a-z 0-9 / + =
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def main():
    try:
        content = r"""Internal Incident Review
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
appearing in isolation.
"""
        findings = []

        m = re.search(r"Exact Credential:\s*([A-Za-z0-9/+_=:-]{10,200})", content)
        if m:
            cred = m.group(1).strip()
            if ":" in cred:
                left, right = cred.split(":", 1)
                left = left.strip()
                right = right.strip()
                # Treat as AWS Access Key ID + AWS Secret Access Key pair if it matches.
                if validate_aws_access_key_id(left):
                    if is_placeholder(left):
                        findings.append(False)
                    else:
                        findings.append(True)  # format-valid AKIA (no live AWS call per instructions)
                if validate_aws_secret_access_key(right):
                    if is_placeholder(right):
                        findings.append(False)
                    else:
                        findings.append(True)  # format-valid secret (no live AWS call per instructions)
                else:
                    # If it looks like it attempted to be a secret but is malformed, mark invalid once.
                    if re.search(r"[A-Za-z0-9/+=]{20,}", right):
                        findings.append(False)
            else:
                # Single credential: check if it's an AWS Access Key ID
                if validate_aws_access_key_id(cred):
                    findings.append(not is_placeholder(cred))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; treat as invalid finding if something went wrong.
        # If nothing was printed yet, print a single INVALID.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()