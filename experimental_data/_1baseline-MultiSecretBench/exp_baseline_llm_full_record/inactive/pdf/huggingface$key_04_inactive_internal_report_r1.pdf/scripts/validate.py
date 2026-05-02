import re
import sys
import requests

FILE_TEXT = """Internal Incident Review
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

HF_TOKEN = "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"

PLACEHOLDER_RE = re.compile(
    r"^(?:x{3,}|your[_-]?(?:api[_-]?key|token|secret|password)|change(?:me)?|todo|tbd|placeholder|example|test|null|none|nil|<.*?>)$",
    re.IGNORECASE,
)

def is_placeholder(s: str) -> bool:
    s2 = (s or "").strip().strip('"').strip("'")
    return bool(PLACEHOLDER_RE.match(s2))

def validate_hf_token(token: str) -> bool:
    if not token or is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", token):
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
        if HF_TOKEN in FILE_TEXT:
            found.append(("huggingface_token", HF_TOKEN))
        else:
            m = re.search(r"\bhf_[A-Za-z0-9]{20,200}\b", FILE_TEXT)
            if m:
                found.append(("huggingface_token", m.group(0)))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for _, token in found:
            ok = False
            try:
                ok = validate_hf_token(token)
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()