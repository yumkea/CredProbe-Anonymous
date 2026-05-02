import re

def is_aws_access_key_id(v: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_aws_secret_access_key(v: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def main():
    try:
        content = """Project Handover Note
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
        m = re.search(r'Exact Credential:\s*([A-Z0-9]+:[A-Za-z0-9/+=]+)', content)
        found = 0
        if m:
            found += 1
            pair = m.group(1)
            parts = pair.split(":", 1)
            if len(parts) == 2 and is_aws_access_key_id(parts[0]) and is_aws_secret_access_key(parts[1]):
                print("[VALID]")
            else:
                print("[INVALID]")
        if found == 0:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()