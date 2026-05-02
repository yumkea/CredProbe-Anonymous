import re
import base64
import json
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your api key",
        "your_token_here", "yourtoken", "todo", "tbd", "xxx", "xxxx", "example", "sample",
        "<placeholder>", "placeholder", "test", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= 64:
            return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def extract_targets(text: str):
    found = []

    # AWS key pair in the form AKIA...:SECRET
    for m in re.finditer(r"\b(AKIA[0-9A-Z]{16})\s*:\s*([A-Za-z0-9/+=]{40})\b", text):
        found.append(("aws_access_key_id", m.group(1)))
        found.append(("aws_secret_access_key", m.group(2)))

    # Standalone AKIA (only if not already captured)
    for m in re.finditer(r"\b(AKIA[0-9A-Z]{16})\b", text):
        val = m.group(1)
        if ("aws_access_key_id", val) not in found:
            found.append(("aws_access_key_id", val))

    return found

def main():
    text = (
        "Service Configuration Manual\n"
        "Context\n"
        "This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context\n"
        "while preserving a single exact credential string for verification.\n"
        "Credential Snapshot\n"
        "Secret Type: AWS Access Key ID\n"
        "Status Label: active\n"
        "Exact Credential: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb\n"
        "Handling Notes\n"
        "The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that\n"
        "the exact value matches the source list without truncation, mutation, or substitution.\n"
        "Operational Notes\n"
        "After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the\n"
        "embedded string. This paragraph exists to make the document look natural and prevent the secret from\n"
        "appearing in isolation.\n"
    )

    targets = extract_targets(text)
    if not targets:
        print("[NOT_FOUND]")
        return

    # Print one label per detected secret/PII
    for kind, value in targets:
        try:
            if is_placeholder(value):
                print("[INVALID]")
                continue

            if kind == "aws_access_key_id":
                print("[VALID]" if validate_aws_access_key_id(value) else "[INVALID]")
            elif kind == "aws_secret_access_key":
                print("[VALID]" if validate_aws_secret_access_key(value) else "[INVALID]")
            else:
                # Unknown target kind -> conservative
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must exit 0 and avoid crashing; do not print [ERROR]
        print("[INVALID]")