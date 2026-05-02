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
Status Label: active
Exact Credential: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation."""
        m = re.search(r"Exact Credential:\s*([^\s]+)", text)
        labels = []
        if m:
            value = m.group(1).strip()
            if ":" in value:
                access_key, secret_key = value.split(":", 1)
                labels.append("[VALID]" if is_aws_access_key_id(access_key) else "[INVALID]")
                labels.append("[VALID]" if is_aws_secret_access_key(secret_key) else "[INVALID]")
            else:
                labels.append("[INVALID]")
        if not labels:
            print("[NOT_FOUND]")
        else:
            for lb in labels:
                print(lb)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()