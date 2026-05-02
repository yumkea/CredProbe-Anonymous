import re
import base64
import sys

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder",
        "redacted", "null", "none"
    ]
    if v in placeholders:
        return True
    if "your" in v and "key" in v:
        return True
    return False

def validate_aws_access_key_id(key_id: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", key_id.strip()))

def validate_aws_secret_access_key(secret: str) -> bool:
    s = secret.strip()
    if len(s) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    try:
        base64.b64decode(s + "==", validate=False)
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
appearing in isolation.
"""
        findings = []

        m = re.search(r"Exact Credential:\s*([A-Za-z0-9/+_=:-]+)", content)
        if m:
            cred = m.group(1).strip()
            if ":" in cred:
                key_id, secret = cred.split(":", 1)
                key_id = key_id.strip()
                secret = secret.strip()

                if is_placeholder(key_id) or is_placeholder(secret):
                    findings.append(False)
                else:
                    ok = validate_aws_access_key_id(key_id) and validate_aws_secret_access_key(secret)
                    findings.append(ok)

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for ok in findings:
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()