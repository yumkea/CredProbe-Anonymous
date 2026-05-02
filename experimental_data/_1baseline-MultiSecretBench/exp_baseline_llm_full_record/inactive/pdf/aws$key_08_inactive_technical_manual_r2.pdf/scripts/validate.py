import re
import base64
import sys

FILE_TEXT = r"""Service Configuration Manual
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

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
    "todo", "tbd", "xxx", "xxxx", "example", "sample", "test", "placeholder", "<placeholder>"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if v in PLACEHOLDERS:
        return True
    for p in PLACEHOLDERS:
        if p in v and len(v) <= 64:
            return True
    return False

def validate_aws_access_key_id(val: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", val))

def validate_aws_secret_access_key(val: str) -> bool:
    # AWS secret access keys are typically 40 chars in base64-ish charset
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", val):
        return False
    try:
        # Not required to decode, but helps reject obviously broken strings
        base64.b64decode(val + "==", validate=False)
        return True
    except Exception:
        return False

def main():
    try:
        findings = []

        m = re.search(r"Exact Credential:\s*([^\s]+)", FILE_TEXT)
        if m:
            cred = m.group(1).strip()
            # Dataset shows "AKIA...:...." (AccessKeyId:SecretAccessKey)
            if ":" in cred:
                akid, sk = cred.split(":", 1)
                if not is_placeholder(akid):
                    findings.append(("aws_access_key_id", akid))
                if not is_placeholder(sk):
                    findings.append(("aws_secret_access_key", sk))
            else:
                # Fallback: try to detect embedded AKIA
                for akid in re.findall(r"\bAKIA[0-9A-Z]{16}\b", cred):
                    if not is_placeholder(akid):
                        findings.append(("aws_access_key_id", akid))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            ok = False
            try:
                if kind == "aws_access_key_id":
                    ok = validate_aws_access_key_id(value)
                elif kind == "aws_secret_access_key":
                    ok = validate_aws_secret_access_key(value)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not raise; print INVALID for any unexpected failure
        print("[INVALID]")

if __name__ == "__main__":
    main()