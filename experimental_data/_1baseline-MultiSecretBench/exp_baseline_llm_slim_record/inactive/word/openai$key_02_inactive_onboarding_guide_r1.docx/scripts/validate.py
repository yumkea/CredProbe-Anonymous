import re
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "dummy", "sample", "replace_me"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"[x*_ -]{4,}", v or ""):
        return True
    return False

def validate_openai_key(key: str) -> bool:
    if not isinstance(key, str) or not key.startswith("sk-") or len(key) < 20:
        return False
    if is_placeholder(key):
        return False
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5,
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def extract_openai_keys(text: str):
    # OpenAI keys generally start with sk- and are long; include underscore and hyphen.
    pattern = re.compile(r"\b(sk-[A-Za-z0-9_\-]{20,})\b")
    keys = []
    for m in pattern.finditer(text):
        k = m.group(1)
        if k not in keys:
            keys.append(k)
    return keys

def main():
    text = """Environment Access Onboarding Guide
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
    found_any = False

    keys = extract_openai_keys(text)
    if keys:
        found_any = True
        for k in keys:
            ok = validate_openai_key(k)
            print("[VALID]" if ok else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID rather than raising.
        print("[INVALID]")