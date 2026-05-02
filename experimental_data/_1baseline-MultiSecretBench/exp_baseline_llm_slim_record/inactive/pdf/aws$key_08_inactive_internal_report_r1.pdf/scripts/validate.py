import re
import base64
import sys

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "sample", "dummy", "test", "<placeholder>", "xxx", "redacted"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"[x*]{4,}", v):
        return True
    return False

def validate_aws_access_key_id(a: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", a.strip()))

def validate_aws_secret_access_key(s: str) -> bool:
    s = s.strip()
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
        text = """Internal Incident Review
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
        found_any = False
        outputs = []

        m = re.search(r"Exact Credential:\s*([A-Z0-9]{20})\s*:\s*([A-Za-z0-9/+=]{40})", text)
        if m:
            found_any = True
            akid = m.group(1)
            secret = m.group(2)

            if is_placeholder(akid) or is_placeholder(secret):
                outputs.append("[INVALID]")
            else:
                ok = validate_aws_access_key_id(akid) and validate_aws_secret_access_key(secret)
                outputs.append("[VALID]" if ok else "[INVALID]")

        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for line in outputs:
            sys.stdout.write(line + "\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()