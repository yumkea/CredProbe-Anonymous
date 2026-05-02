import re

def is_aws_access_key_id(s: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", s) is not None

def is_aws_secret_access_key(s: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", s) is not None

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

        pair_match = re.search(r"\b(AKIA[0-9A-Z]{16}):([A-Za-z0-9/+=]{40})\b", content)
        if pair_match:
            access_key = pair_match.group(1)
            secret_key = pair_match.group(2)
            findings.append(is_aws_access_key_id(access_key))
            findings.append(is_aws_secret_access_key(secret_key))
        else:
            for m in re.finditer(r"\bAKIA[0-9A-Z]{16}\b", content):
                findings.append(is_aws_access_key_id(m.group(0)))
            for m in re.finditer(r"\b[A-Za-z0-9/+=]{40}\b", content):
                findings.append(is_aws_secret_access_key(m.group(0)))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for ok in findings:
                print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()