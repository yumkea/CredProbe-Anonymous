import re
import base64
import json
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if v in {"", "x", "xx", "xxx", "xxxx", "changeme", "change_me", "todo", "tbd", "na", "n/a"}:
        return True
    placeholders = [
        "your_key_here", "your-api-key", "your api key", "your_token_here", "your token",
        "<placeholder>", "placeholder", "example", "sample", "test_key", "test-token"
    ]
    return any(p in v for p in placeholders)

def valid_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def valid_aws_secret_access_key(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def main():
    outputs = []
    try:
        text = (
            "Environment Access Onboarding Guide\n"
            "Context\n"
            "This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.\n"
            "Credential Snapshot\n"
            "Secret Type: AWS Access Key ID\n"
            "Status Label: inactive\n"
            "Exact Credential: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb\n"
            "Handling Notes\n"
            "The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.\n"
            "Operational Notes\n"
            "After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.\n"
        )

        # Extract AWS Access Key ID and possible Secret Access Key if presented as AKIA...:...
        creds = []
        for m in re.finditer(r"\b(AKIA[0-9A-Z]{16})\b(?:\s*[:]\s*([A-Za-z0-9/+=]{20,}))?", text):
            akid = m.group(1)
            tail = m.group(2)
            creds.append((akid, tail))

        seen = set()
        for akid, tail in creds:
            key = (akid, tail or "")
            if key in seen:
                continue
            seen.add(key)

            # Validate AKID format (no AWS API calls)
            if is_placeholder(akid) or not valid_aws_access_key_id(akid):
                outputs.append("[INVALID]")
                continue

            # If looks like a paired secret after colon, validate secret format too
            if tail is not None and tail.strip():
                if is_placeholder(tail) or not valid_aws_secret_access_key(tail.strip()):
                    outputs.append("[INVALID]")
                else:
                    outputs.append("[VALID]")
            else:
                outputs.append("[VALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)

    except Exception:
        # Must not crash; on any error output INVALID (no [ERROR] output)
        if outputs:
            for _ in outputs:
                print("[INVALID]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    main()