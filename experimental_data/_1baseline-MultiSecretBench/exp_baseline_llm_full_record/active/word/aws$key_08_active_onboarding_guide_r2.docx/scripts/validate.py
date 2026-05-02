import re
import base64
import json
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if v in {"", "null", "none", "nil"}:
        return True
    placeholders = [
        "changeme", "change_me", "your_key", "yourkey", "your api key", "your_api_key",
        "your_token", "yourtoken", "your_password", "yourpassword",
        "todo", "tbd", "xxx", "xxxxx", "example", "sample", "test",
        "<placeholder>", "{placeholder}", "[placeholder]"
    ]
    for p in placeholders:
        if p in v:
            return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    sak = sak.strip()
    if len(sak) != 40:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak))

def main():
    try:
        content = """Environment Access Onboarding Guide
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: AWS Access Key ID
Status Label: active
Exact Credential: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""
        findings = []

        # Detect AWS Access Key ID and possible Secret Access Key in "AKIA...:...." form
        m = re.search(r"\b(AKIA[0-9A-Z]{16})\s*:\s*([^\s]+)\b", content)
        if m:
            akid = m.group(1).strip()
            candidate_secret = m.group(2).strip()

            if validate_aws_access_key_id(akid) and not is_placeholder(akid):
                findings.append(("aws_access_key_id", akid, True))
            else:
                findings.append(("aws_access_key_id", akid, False))

            # If second part matches secret format, validate it; else ignore to reduce false positives
            if validate_aws_secret_access_key(candidate_secret):
                if not is_placeholder(candidate_secret):
                    findings.append(("aws_secret_access_key", candidate_secret, True))
                else:
                    findings.append(("aws_secret_access_key", candidate_secret, False))

        if not findings:
            print("[NOT_FOUND]")
            return

        for _, _, ok in findings:
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not crash; on any exception output INVALID (not ERROR)
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()