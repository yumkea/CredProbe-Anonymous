import re
import base64
import sys

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtoken", "your_token", "todo", "tbd", "xxx", "xxxx", "<placeholder>",
        "example", "sample", "test", "not_a_real_key"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "replace" in v:
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()) is not None

def validate_aws_secret_access_key(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    if re.fullmatch(r"[A-Za-z0-9/+=]{40}", s) is None:
        return False
    try:
        base64.b64decode(s + "==", validate=False)
    except Exception:
        return False
    return True

def main():
    try:
        content = """Project Handover Note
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

        m = re.search(r"Exact Credential:\s*([A-Za-z0-9+/=:\-_.]+)", content)
        if m:
            cred = m.group(1).strip()
            if ":" in cred:
                akid, sak = cred.split(":", 1)
                if validate_aws_access_key_id(akid) and not is_placeholder(akid):
                    findings.append(("aws_access_key_id", akid))
                if validate_aws_secret_access_key(sak) and not is_placeholder(sak):
                    findings.append(("aws_secret_access_key", sak))
                elif re.fullmatch(r"[A-Za-z0-9/+=]{20,80}", sak or "") and not is_placeholder(sak):
                    findings.append(("aws_secret_access_key_candidate", sak))
            else:
                if validate_aws_access_key_id(cred) and not is_placeholder(cred):
                    findings.append(("aws_access_key_id", cred))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, val in findings:
            try:
                if kind == "aws_access_key_id":
                    print("[VALID]" if validate_aws_access_key_id(val) else "[INVALID]")
                elif kind in ("aws_secret_access_key", "aws_secret_access_key_candidate"):
                    if is_placeholder(val):
                        print("[INVALID]")
                    else:
                        print("[VALID]" if validate_aws_secret_access_key(val) else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()