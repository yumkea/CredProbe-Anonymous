import re
import sys
import requests

TEXT = """Project Handover Note
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Hugging Face API Token
Status Label: inactive
Exact Credential: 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
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""

PLACEHOLDER_RE = re.compile(
    r"^(?:x{3,}|changeme|change_me|your[_-]?(?:api[_-]?)?key[_-]?here|todo|tbd|null|none|example|test|placeholder|<.*?>)$",
    re.IGNORECASE,
)

def is_placeholder(s: str) -> bool:
    s2 = s.strip().strip('"').strip("'").strip()
    return bool(PLACEHOLDER_RE.match(s2))

def validate_hf_token(token: str, timeout: float = 5.0) -> bool:
    if is_placeholder(token) or not token.startswith("hf_") or len(token) < 12:
        return False
    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {token}"}
    try:
        r = requests.get(url, headers=headers, timeout=timeout)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def extract_secrets(text: str):
    found = []

    # HuggingFace token
    for m in re.finditer(r"\bhf_[A-Za-z0-9]{20,}\b", text):
        found.append(("huggingface_token", m.group(0)))

    # De-duplicate while preserving order
    seen = set()
    uniq = []
    for t, v in found:
        key = (t, v)
        if key not in seen:
            seen.add(key)
            uniq.append((t, v))
    return uniq

def main():
    try:
        items = extract_secrets(TEXT)
        if not items:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in items:
            ok = False
            if typ == "huggingface_token":
                ok = validate_hf_token(val)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; treat as invalid finding if any, else not found
        try:
            items = extract_secrets(TEXT)
            if not items:
                sys.stdout.write("[NOT_FOUND]\n")
            else:
                for _ in items:
                    sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[NOT_FOUND]\n")

if __name__ == "__main__":
    main()