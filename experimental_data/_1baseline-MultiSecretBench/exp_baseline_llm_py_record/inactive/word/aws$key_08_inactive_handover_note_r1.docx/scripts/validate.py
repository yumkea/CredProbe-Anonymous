import re
import base64
import sys

CONTENT = r"""Project Handover Note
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

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "todo", "tbd",
    "example", "sample", "dummy", "placeholder", "<placeholder>", "xxxx", "xxx", "test"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('\'"').lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"[x*]{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid))

def validate_aws_secret_access_key(sak: str) -> bool:
    # Common AWS secret key format: 40 chars in base64-like alphabet
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak):
        return False
    # sanity: try base64 decode with padding (may not be strictly padded)
    try:
        padded = sak + "=" * ((4 - len(sak) % 4) % 4)
        base64.b64decode(padded, validate=False)
        return True
    except Exception:
        return False

def main():
    try:
        found_any = False
        outputs = []

        # Extract the exact credential line value if present
        m = re.search(r"Exact Credential:\s*([^\s]+)", CONTENT)
        if m:
            found_any = True
            cred = m.group(1).strip()

            # This file contains "AKIA...:...." (AccessKeyId:SecretAccessKey)
            if ":" in cred:
                left, right = cred.split(":", 1)
                left = left.strip()
                right = right.strip()
                if is_placeholder(cred) or is_placeholder(left) or is_placeholder(right):
                    outputs.append("[INVALID]")
                else:
                    ok = validate_aws_access_key_id(left) and validate_aws_secret_access_key(right)
                    outputs.append("[VALID]" if ok else "[INVALID]")
            else:
                # Validate as Access Key ID only
                if is_placeholder(cred):
                    outputs.append("[INVALID]")
                else:
                    outputs.append("[VALID]" if validate_aws_access_key_id(cred) else "[INVALID]")

        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for line in outputs:
            sys.stdout.write(line + "\n")

    except Exception:
        # Must not crash; treat as invalid finding if anything was being validated, else NOT_FOUND.
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()