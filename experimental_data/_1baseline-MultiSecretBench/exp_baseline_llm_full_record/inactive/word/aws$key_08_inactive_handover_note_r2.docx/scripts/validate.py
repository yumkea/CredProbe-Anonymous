import re
import base64
import sys

TEXT = """Project Handover Note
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

PLACEHOLDER_RE = re.compile(
    r'^(?:x+|your[_-]?(?:api[_-]?key|key|token|secret|password)|changeme|change[_-]?me|todo|tbd|null|none|example|test|sample|<.*?>)$',
    re.IGNORECASE
)

def is_placeholder(s: str) -> bool:
    s2 = s.strip().strip('\'"')
    if not s2:
        return True
    if PLACEHOLDER_RE.match(s2):
        return True
    if s2.lower() in {"password", "secret", "token", "apikey", "api_key", "key"}:
        return True
    return False

def validate_aws_access_key_id(key: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", key.strip()))

def validate_aws_secret_access_key(sk: str) -> bool:
    sk = sk.strip()
    if len(sk) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", sk):
        return False
    try:
        base64.b64decode(sk + "==", validate=False)
    except Exception:
        return False
    return True

def main():
    try:
        found_validations = []

        # Extract "Exact Credential: <AKIA...>:<secret>"
        m = re.search(r"Exact Credential:\s*([A-Z0-9]{4}[A-Z0-9]{16})\:([A-Za-z0-9/+=]{10,})", TEXT)
        if m:
            akid = m.group(1)
            secret = m.group(2)

            # Validate each detected secret separately => one label per secret/PII found
            if is_placeholder(akid):
                found_validations.append(False)
            else:
                found_validations.append(validate_aws_access_key_id(akid))

            if is_placeholder(secret):
                found_validations.append(False)
            else:
                found_validations.append(validate_aws_secret_access_key(secret))

        if not found_validations:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for ok in found_validations:
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

    except Exception:
        # Must not crash; output INVALID for the attempted validation unit
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()