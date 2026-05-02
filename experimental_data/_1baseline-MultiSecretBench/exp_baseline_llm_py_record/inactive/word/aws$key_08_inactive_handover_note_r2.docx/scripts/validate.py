import re
import base64

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example", "test"
    ]
    if s in placeholders:
        return True
    if "your_" in s and "key" in s:
        return True
    return False

def validate_aws_access_key_id(v: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v.strip()) is not None

def validate_aws_secret_access_key(v: str) -> bool:
    s = v.strip()
    if len(s) != 40:
        return False
    if re.fullmatch(r"[A-Za-z0-9/+=]{40}", s) is None:
        return False
    try:
        base64.b64decode(s + "==", validate=True)
        return True
    except Exception:
        return False

def main():
    outputs = []
    try:
        content = r"""Project Handover Note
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
        # Extract AWS Access Key ID + Secret Access Key pair from the exact credential line
        m = re.search(r"\b(AKIA[0-9A-Z]{16})\s*:\s*([A-Za-z0-9/+=]{40})\b", content)
        found_any = False
        if m:
            found_any = True
            akid = m.group(1)
            sak = m.group(2)

            # Validate Access Key ID format
            if is_placeholder(akid):
                outputs.append("[INVALID]")
            else:
                outputs.append("[VALID]" if validate_aws_access_key_id(akid) else "[INVALID]")

            # Validate Secret Access Key format
            if is_placeholder(sak):
                outputs.append("[INVALID]")
            else:
                outputs.append("[VALID]" if validate_aws_secret_access_key(sak) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
            return

        for line in outputs:
            print(line)
    except Exception:
        # Must not crash; treat as invalid finding if something went wrong.
        if outputs:
            for _ in outputs:
                print("[INVALID]")
        else:
            print("[NOT_FOUND]")

if __name__ == "__main__":
    main()