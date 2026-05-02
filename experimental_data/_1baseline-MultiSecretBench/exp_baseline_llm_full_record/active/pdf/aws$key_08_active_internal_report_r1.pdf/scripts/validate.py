import re, sys, base64

def is_placeholder(s: str) -> bool:
    s2 = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo", "tbd",
        "<placeholder>", "placeholder", "example", "sample", "test", "xxx", "xxxx", "redacted"
    ]
    if s2 in placeholders:
        return True
    if all(c in "x*-" for c in s2) and len(s2) >= 3:
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    sak = sak.strip()
    if len(sak) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak):
        return False
    try:
        base64.b64decode(sak + "==", validate=True)
        return True
    except Exception:
        return False

def main():
    try:
        content = """Internal Incident Review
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
appearing in isolation.
"""
        findings = []

        # Extract "Exact Credential: <AKIA...>:<secret>"
        m = re.search(r"Exact Credential:\s*(AKIA[0-9A-Z]{16})\s*:\s*([A-Za-z0-9/+=]{20,80})", content)
        if m:
            akid = m.group(1)
            sak = m.group(2)
            findings.append(("aws_akid", akid))
            findings.append(("aws_sak", sak))

        # Also detect standalone AKIA patterns (avoid duplicates)
        for akid in set(re.findall(r"\bAKIA[0-9A-Z]{16}\b", content)):
            if ("aws_akid", akid) not in findings:
                findings.append(("aws_akid", akid))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, val in findings:
            if is_placeholder(val):
                print("[INVALID]")
                continue

            if kind == "aws_akid":
                print("[VALID]" if validate_aws_access_key_id(val) else "[INVALID]")
            elif kind == "aws_sak":
                print("[VALID]" if validate_aws_secret_access_key(val) else "[INVALID]")
            else:
                print("[INVALID]")

    except Exception:
        # Must not crash; treat as invalid finding only if we had any, else not_found.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)