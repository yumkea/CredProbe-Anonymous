import re
import sys
import json
import base64
import requests

def is_placeholder(s: str) -> bool:
    s_l = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your_api_key",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example", "test", "dummy",
        "sample", "replace_me", "replace-me", "redacted"
    ]
    if s_l in placeholders:
        return True
    if any(p in s_l for p in ["your ", "your_", "your-", "insert", "replace", "example", "dummy"]):
        return True
    return False

def validate_openai_key_live(key: str, timeout: float = 5.0) -> str:
    if not isinstance(key, str) or len(key.strip()) < 20:
        return "[INVALID]"
    if is_placeholder(key):
        return "[INVALID]"
    if not key.startswith("sk-"):
        return "[INVALID]"
    # Live validation
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        # Other statuses: treat as invalid per strict labeling (avoid false VALID)
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        content = r"""Environment Access Onboarding Guide
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: OpenAI API Key
Status Label: active
Exact Credential: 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
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""
        found = []

        # OpenAI key detection (sk-)
        # Prefer extracting the exact credential after "Exact Credential:"
        m = re.search(r'Exact Credential:\s*(sk-[A-Za-z0-9_\-]{20,})', content)
        if m:
            found.append(("openai", m.group(1).strip()))
        else:
            # fallback: any sk- token-like string
            for m2 in re.finditer(r'\b(sk-[A-Za-z0-9_\-]{20,})\b', content):
                found.append(("openai", m2.group(1).strip()))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        # Deduplicate
        seen = set()
        unique = []
        for kind, val in found:
            k = (kind, val)
            if k not in seen:
                seen.add(k)
                unique.append((kind, val))

        for kind, val in unique:
            if kind == "openai":
                sys.stdout.write(validate_openai_key_live(val) + "\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID for safety
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()