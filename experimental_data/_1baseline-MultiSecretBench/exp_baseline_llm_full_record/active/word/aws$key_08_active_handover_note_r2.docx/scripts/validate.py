import re
import base64
import sys

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key-here", "todo",
        "example", "test", "<placeholder>", "placeholder", "xxxx", "xxx", "dummy"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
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
        return True
    except Exception:
        return False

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

        m = re.search(r"\b(AKIA[0-9A-Z]{16})\s*:\s*([A-Za-z0-9/+=]{40})\b", text)
        if m:
            akid = m.group(1)
            sak = m.group(2)
            findings.append(("aws_akid", akid))
            findings.append(("aws_sak", sak))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, val in findings:
            try:
                if is_placeholder(val):
                    print("[INVALID]")
                    continue
                if kind == "aws_akid":
                    print("[VALID]" if valid_aws_access_key_id(val) else "[INVALID]")
                elif kind == "aws_sak":
                    print("[VALID]" if valid_aws_secret_access_key(val) else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)