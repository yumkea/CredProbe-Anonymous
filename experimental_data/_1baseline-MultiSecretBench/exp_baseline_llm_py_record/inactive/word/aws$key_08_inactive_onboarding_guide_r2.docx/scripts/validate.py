import re
import base64
import sys
import json
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your-api-key-here", "yourapikeyhere",
    "your_token_here", "yourtokenhere", "todo", "tbd", "example", "sample", "test",
    "xxx", "xxxx", "<placeholder>", "placeholder", "redacted", "null", "none"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if v in PLACEHOLDERS:
        return True
    if any(p in v for p in ["your_", "your-", "replace_me", "replace-me", "enter_", "enter-"]):
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_aws_access_key_id(val: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", val.strip()))

def validate_aws_secret_access_key(val: str) -> bool:
    s = val.strip()
    if len(s) != 40:
        return False
    # AWS Secret Access Key charset (base64-like, without padding commonly)
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def main():
    try:
        text = """Environment Access Onboarding Guide
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: AWS Access Key ID
Status Label: inactive
Exact Credential: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""

        findings = []

        # Extract the exact credential line (prefer under-reporting)
        m = re.search(r"Exact Credential:\s*([A-Za-z0-9+/=_:-]+)", text)
        if m:
            cred = m.group(1).strip()
            # In this document it's AccessKeyId:SecretAccessKey
            if ":" in cred:
                akid, sak = cred.split(":", 1)
                if validate_aws_access_key_id(akid) and validate_aws_secret_access_key(sak) and not is_placeholder(cred):
                    findings.append(True)   # format-valid
                else:
                    findings.append(False)

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for ok in findings:
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID for any runtime issues
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()