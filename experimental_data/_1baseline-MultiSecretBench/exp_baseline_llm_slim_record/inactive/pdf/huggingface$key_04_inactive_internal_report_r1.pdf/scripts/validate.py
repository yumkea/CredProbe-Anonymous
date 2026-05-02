import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

import requests


FILE_TEXT = r"""Internal Incident Review
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Hugging Face API Token
Status Label: inactive
Exact Credential: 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
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""


PLACEHOLDER_RE = re.compile(
    r"(?:^|[\W_])("
    r"changeme|change_me|replace_me|replace-this|your[_-]?key|your[_-]?token|your[_-]?secret|"
    r"todo|tbd|fixme|example|sample|dummy|test|testing|placeholder|"
    r"xxx+|0000+|asdf+|qwer+|"
    r"<[^>]+>"
    r")(?:$|[\W_])",
    re.IGNORECASE,
)


def is_placeholder(s: str) -> bool:
    if not s:
        return True
    if PLACEHOLDER_RE.search(s.strip()):
        return True
    low = s.strip().lower()
    if low in {"null", "none", "nil", "n/a"}:
        return True
    return False


def validate_hf_token(token: str) -> bool:
    if not token.startswith("hf_"):
        return False
    if is_placeholder(token):
        return False
    # Basic format len check (HF tokens commonly 37+ chars total); keep lenient
    if len(token) < 20:
        return False
    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {token}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False


def main():
    try:
        found = []

        # Hugging Face token
        for m in re.finditer(r"(?<![A-Za-z0-9_])(hf_[A-Za-z0-9]{10,})(?![A-Za-z0-9_])", FILE_TEXT):
            found.append(("hf_token", m.group(1)))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in found:
            ok = False
            try:
                if kind == "hf_token":
                    ok = validate_hf_token(val)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not raise; on any unexpected error, emit INVALID once to keep exit code 0.
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass


if __name__ == "__main__":
    main()