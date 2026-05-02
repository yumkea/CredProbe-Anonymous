import re, base64, sys

def is_placeholder(s: str) -> bool:
    s_low = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "xxx", "example", "<placeholder>", "placeholder", "test"
    ]
    if s_low in placeholders:
        return True
    if re.fullmatch(r"x{3,}", s_low or ""):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()) is not None

def validate_aws_secret_access_key(sak: str) -> bool:
    sak = sak.strip()
    if len(sak) != 40:
        return False
    # AWS secret access keys are base64-like with + / =
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak) is not None

def main():
    try:
        content = """Environment Access Onboarding Guide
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

        m = re.search(r"Exact Credential:\s*([A-Za-z0-9+/=:_-]+)", content)
        if m:
            cred = m.group(1).strip()
            # Specifically handle AKIA...:... pattern
            if ":" in cred:
                left, right = cred.split(":", 1)
                left = left.strip()
                right = right.strip()
                if validate_aws_access_key_id(left):
                    # validate secret key format if present
                    if is_placeholder(right) or is_placeholder(left):
                        findings.append(False)
                    else:
                        findings.append(validate_aws_secret_access_key(right))
            else:
                if validate_aws_access_key_id(cred):
                    findings.append(not is_placeholder(cred) and True)

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for ok in findings:
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; treat as invalid when something unexpected happens
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()