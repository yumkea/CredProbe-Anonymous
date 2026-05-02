import re
import sys
import requests

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    if not s:
        return True
    placeholders = [
        "changeme", "change_me", "your_key", "your_api_key", "your token", "your-token",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example", "sample",
        "test", "dummy", "null", "none"
    ]
    if s in placeholders:
        return True
    for p in placeholders:
        if p in s and len(s) <= 40:
            return True
    return False

def validate_openai_key_live(key: str, timeout: float = 5.0) -> bool:
    # Live validation: call OpenAI models endpoint; 200 => valid, 401/403 => invalid.
    # Any other status treated as invalid for this pipeline.
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    labels = []

    text = r"""Project Handover Note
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

    # Detect OpenAI API key(s) (sk- prefix, including sk-proj-).
    candidates = set(re.findall(r"\bsk-[A-Za-z0-9_\-]{20,}\b", text))
    for key in candidates:
        try:
            if is_placeholder(key) or len(key) < 30:
                labels.append("[INVALID]")
                continue
            ok = validate_openai_key_live(key)
            labels.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            labels.append("[INVALID]")

    if not labels:
        sys.stdout.write("[NOT_FOUND]\n")
    else:
        sys.stdout.write("\n".join(labels) + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID on failure.
        sys.stdout.write("[INVALID]\n")
        sys.exit(0)