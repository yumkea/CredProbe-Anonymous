import re
import sys

import requests


def is_placeholder(s: str) -> bool:
    s2 = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key", "your token",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "sample", "test",
        "replace_me", "replaceme", "dummy", "null", "none",
    ]
    if s2 in placeholders:
        return True
    if any(p in s2 for p in ["your_", "replace_", "example_", "sample_"]) and len(s2) <= 64:
        return True
    return False


def validate_huggingface_token(tok: str, timeout: float = 5.0) -> bool:
    if not isinstance(tok, str) or not tok.startswith("hf_") or len(tok) < 10:
        return False
    if is_placeholder(tok):
        return False
    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {tok}"}
    try:
        r = requests.get(url, headers=headers, timeout=timeout)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False


def extract_tokens(text: str):
    tokens = set()
    for m in re.finditer(r"\bhf_[A-Za-z0-9]{20,}\b", text):
        tokens.add(m.group(0))
    return list(tokens)


def main():
    try:
        content = (
            "Service Configuration Manual\n"
            "Context\n"
            "This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context\n"
            "while preserving a single exact credential string for verification.\n"
            "Credential Snapshot\n"
            "Secret Type: Hugging Face API Token\n"
            "Status Label: active\n"
            "Exact Credential: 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\n"
            "Handling Notes\n"
            "The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that\n"
            "the exact value matches the source list without truncation, mutation, or substitution.\n"
            "Operational Notes\n"
            "After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the\n"
            "embedded string. This paragraph exists to make the document look natural and prevent the secret from\n"
            "appearing in isolation.\n"
        )

        found = extract_tokens(content)

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for tok in found:
            ok = validate_huggingface_token(tok)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")


if __name__ == "__main__":
    main()