import re
import sys
import requests

TEXT = """Environment Access Onboarding Guide
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Hugging Face API Token
Status Label: active
Exact Credential: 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
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""

PLACEHOLDER_RE = re.compile(
    r"^(?:x+|test|example|sample|dummy|placeholder|your[_-]?(?:api[_-]?key|token|secret|password)|changeme|todo|tbd|null|none|na|n/a)$",
    re.IGNORECASE,
)

def is_placeholder(s: str) -> bool:
    v = s.strip()
    if not v:
        return True
    if PLACEHOLDER_RE.match(v):
        return True
    if "<" in v and ">" in v:
        return True
    return False

def validate_huggingface_token(tok: str) -> bool:
    if is_placeholder(tok):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,120}", tok):
        return False
    url = "https://huggingface.co/api/whoami-v2"
    try:
        r = requests.get(url, headers={"Authorization": f"Bearer {tok}"}, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    try:
        findings = []

        # HuggingFace tokens
        for m in re.finditer(r"\bhf_[A-Za-z0-9]{20,120}\b", TEXT):
            findings.append(("hf_token", m.group(0)))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in findings:
            ok = False
            try:
                if kind == "hf_token":
                    ok = validate_huggingface_token(value)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID for any unexpected failure
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()