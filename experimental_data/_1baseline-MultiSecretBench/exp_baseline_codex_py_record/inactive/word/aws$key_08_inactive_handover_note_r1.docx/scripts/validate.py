import re

def is_aws_access_key_id(v: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_aws_secret_access_key(v: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def main():
    try:
        text = """Project Handover Note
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
        labels = []

        pair_match = re.search(r'Exact Credential:\s*([A-Z0-9]{20}):([A-Za-z0-9/+=]{40})', text)
        if pair_match:
            akid = pair_match.group(1)
            sk = pair_match.group(2)
            labels.append("[VALID]" if is_aws_access_key_id(akid) else "[INVALID]")
            labels.append("[VALID]" if is_aws_secret_access_key(sk) else "[INVALID]")
        else:
            akids = re.findall(r'\bAKIA[0-9A-Z]{16}\b', text)
            for a in akids:
                labels.append("[VALID]" if is_aws_access_key_id(a) else "[INVALID]")

            secrets = re.findall(r'(?<![A-Za-z0-9/+=])[A-Za-z0-9/+=]{40}(?![A-Za-z0-9/+=])', text)
            for s in secrets:
                labels.append("[VALID]" if is_aws_secret_access_key(s) else "[INVALID]")

        if not labels:
            print("[NOT_FOUND]")
        else:
            for lb in labels:
                print(lb)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()