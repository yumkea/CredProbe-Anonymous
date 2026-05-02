import re

def is_aws_access_key_id(s):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", s) is not None

def is_aws_secret_access_key(s):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", s) is not None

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
appearing in isolation."""
        found = []

        pair_matches = re.findall(r"(AKIA[0-9A-Z]{16}):([A-Za-z0-9/+=]{40})", text)
        for akid, sak in pair_matches:
            found.append(("aws_access_key_id", akid))
            found.append(("aws_secret_access_key", sak))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "aws_access_key_id":
                print("[VALID]" if is_aws_access_key_id(val) else "[INVALID]")
            elif typ == "aws_secret_access_key":
                print("[VALID]" if is_aws_secret_access_key(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()