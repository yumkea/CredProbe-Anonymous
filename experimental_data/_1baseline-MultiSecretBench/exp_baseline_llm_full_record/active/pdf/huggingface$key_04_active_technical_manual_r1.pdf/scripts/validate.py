import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

import requests


TOKEN = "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"


def safe_print(label):
    sys.stdout.write(label + "\n")


def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example", "test",
        "dummy", "sample", "redacted", "null", "none",
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False


def validate_huggingface_token(tok: str) -> bool:
    if not tok.startswith("hf_") or len(tok) < 10:
        return False
    if is_placeholder(tok):
        return False
    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {tok}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Other statuses: treat as invalid (cannot verify as usable)
        return False
    except Exception:
        return False


def extract_candidates(text: str):
    found = []
    # HuggingFace tokens
    for m in re.finditer(r"\bhf_[A-Za-z0-9]{20,}\b", text):
        found.append(("huggingface_token", m.group(0)))
    return found


def main():
    try:
        file_text = (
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

        candidates = extract_candidates(file_text)

        # Deduplicate while preserving order
        seen = set()
        uniq = []
        for typ, val in candidates:
            key = (typ, val)
            if key not in seen:
                seen.add(key)
                uniq.append((typ, val))

        if not uniq:
            safe_print("[NOT_FOUND]")
            return

        for typ, val in uniq:
            ok = False
            try:
                if typ == "huggingface_token":
                    ok = validate_huggingface_token(val)
                else:
                    ok = False
            except Exception:
                ok = False
            safe_print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not raise; print INVALID on unexpected error to keep exit code 0.
        try:
            safe_print("[INVALID]")
        except Exception:
            pass


if __name__ == "__main__":
    main()