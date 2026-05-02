import re

def is_aws_access_key_id(s):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", s) is not None

def is_aws_secret_access_key(s):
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
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation."""
        found = False

        pair_match = re.search(r"(AKIA[0-9A-Z]{16}):([A-Za-z0-9/+=]{40})", content)
        if pair_match:
            found = True
            akid = pair_match.group(1)
            sak = pair_match.group(2)
            if is_aws_access_key_id(akid) and is_aws_secret_access_key(sak):
                print("[VALID]")
                print("[VALID]")
            else:
                print("[INVALID]")
                print("[INVALID]")
        else:
            # Fallback independent detection
            akids = re.findall(r"\bAKIA[0-9A-Z]{16}\b", content)
            saks = re.findall(r"\b[A-Za-z0-9/+=]{40}\b", content)
            for a in akids:
                found = True
                print("[VALID]" if is_aws_access_key_id(a) else "[INVALID]")
            for s in saks:
                found = True
                print("[VALID]" if is_aws_secret_access_key(s) else "[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()