import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

import requests


TEXT = r"""Project Handover Note
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: OpenAI API Key
Status Label: inactive
Exact Credential: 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
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""


PLACEHOLDER_RE = re.compile(
    r"(?i)\b(xxx+|changeme|change_me|your[_-]?(api[_-]?key|token|secret|password|passwd|pwd)|todo|tbd|placeholder|example|sample|test(key|token|secret)?)\b"
)


def is_placeholder(val: str) -> bool:
    if not val:
        return True
    v = val.strip().strip('\'"')
    if len(v) < 4:
        return True
    return bool(PLACEHOLDER_RE.search(v))


def validate_openai_key_live(key: str, timeout: float = 5.0) -> bool:
    # Live validation per instructions: call models endpoint
    headers = {"Authorization": f"Bearer {key}"}
    r = requests.get("https://api.openai.com/v1/models", headers=headers, timeout=timeout)
    if r.status_code == 200:
        return True
    if r.status_code in (401, 403):
        return False
    return False


def extract_openai_keys(text: str):
    # Include both sk- and sk-proj- formats
    # Token chars: letters, digits, underscore, hyphen
    pat = re.compile(r"\bsk(?:-proj)?-[A-Za-z0-9_\-]{20,}\b")
    return list(dict.fromkeys(pat.findall(text)))


def main():
    try:
        findings = []

        # Detect OpenAI tokens
        for k in extract_openai_keys(TEXT):
            findings.append(("openai_key", k))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in findings:
            try:
                if is_placeholder(val):
                    sys.stdout.write("[INVALID]\n")
                    continue

                if kind == "openai_key":
                    ok = validate_openai_key_live(val)
                    sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not raise; print INVALID on any unexpected error.
        sys.stdout.write("[INVALID]\n")


if __name__ == "__main__":
    main()