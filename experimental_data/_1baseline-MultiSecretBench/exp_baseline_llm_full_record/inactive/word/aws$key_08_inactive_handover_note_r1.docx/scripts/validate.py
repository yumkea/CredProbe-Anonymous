import re
import base64
import json
import socket
from urllib.parse import urlparse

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

PLACEHOLDER_RE = re.compile(
    r"(?:^|[\W_])("
    r"xxx|xxxx|your[_-]?key|your[_-]?token|changeme|change_me|todo|tbd|placeholder|example|sample|test|dummy|none|null|nil"
    r")(?:$|[\W_])",
    re.IGNORECASE,
)

def is_placeholder(val: str) -> bool:
    v = (val or "").strip()
    if not v:
        return True
    if PLACEHOLDER_RE.search(v):
        return True
    if v.strip("<>\"'").lower() in {"", "xxx", "your_key_here", "your_token_here", "changeme"}:
        return True
    return False

def aws_access_key_id_valid(a: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", a.strip()))

def aws_secret_access_key_valid(s: str) -> bool:
    ss = s.strip()
    if len(ss) != 40:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", ss))

def safe_print_label(label: str):
    # label must be one of specified outputs; print only the label
    if label not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        label = "[INVALID]"
    print(label)

def main():
    found_any = False

    # Detect the embedded AWS credential pair "AKIA...:secret"
    # (Prefer under-reporting: only capture the exact pattern with colon and 40-char secret.)
    pair_re = re.compile(r"\b(AKIA[0-9A-Z]{16}):([A-Za-z0-9/+=]{40})\b")
    pairs = pair_re.findall(CONTENT)

    for akid, secret in pairs:
        found_any = True
        try:
            if is_placeholder(akid) or is_placeholder(secret):
                safe_print_label("[INVALID]")
                continue
            if aws_access_key_id_valid(akid) and aws_secret_access_key_valid(secret):
                # Per requirements: do NOT call AWS API; format check only.
                safe_print_label("[VALID]")
            else:
                safe_print_label("[INVALID]")
        except Exception:
            safe_print_label("[INVALID]")

    if not found_any:
        safe_print_label("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must always exit 0 and must not output [ERROR]
        safe_print_label("[INVALID]")