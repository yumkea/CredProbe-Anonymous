import re
import base64
import sys

def is_placeholder(s: str) -> bool:
    t = s.strip().lower()
    if not t:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "placeholder", "<placeholder>", "example", "sample", "test", "xxx", "xxxxx", "null", "none"
    ]
    if t in placeholders:
        return True
    if "your_" in t and ("key" in t or "token" in t or "secret" in t or "password" in t):
        return True
    return False

def valid_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def valid_aws_secret_access_key(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    try:
        base64.b64decode(s + "==", validate=False)
    except Exception:
        return False
    return True

def main():
    try:
        text = """Project Handover Note
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: AWS Access Key ID
Status Label: active
Exact Credential: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""
        findings = []

        m = re.search(r"\b(AKIA[0-9A-Z]{16})\b\s*:\s*([A-Za-z0-9/+=]{40})\b", text)
        if m:
            akid = m.group(1)
            sak = m.group(2)
            findings.append(("aws_akid", akid))
            findings.append(("aws_sak", sak))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in findings:
            try:
                if is_placeholder(val):
                    sys.stdout.write("[INVALID]\n")
                    continue

                if kind == "aws_akid":
                    sys.stdout.write("[VALID]\n" if valid_aws_access_key_id(val) else "[INVALID]\n")
                elif kind == "aws_sak":
                    sys.stdout.write("[VALID]\n" if valid_aws_secret_access_key(val) else "[INVALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()