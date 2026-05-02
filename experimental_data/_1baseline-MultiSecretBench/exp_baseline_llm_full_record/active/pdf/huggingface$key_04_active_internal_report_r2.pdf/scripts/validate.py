import re
import sys
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "placeholder", "<placeholder>", "example", "sample", "test", "xxx", "redacted"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and "key" in v:
        return True
    return False

def validate_hf_token(tok: str) -> bool:
    if is_placeholder(tok):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", tok.strip()):
        return False
    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {tok.strip()}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def extract_candidates(text: str):
    found = []
    for m in re.finditer(r"\bhf_[A-Za-z0-9]{20,200}\b", text):
        found.append(("huggingface_token", m.group(0)))
    return found

def main():
    try:
        content = (
            "Internal Incident Review\n"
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

        candidates = extract_candidates(content)
        if not candidates:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in candidates:
            ok = False
            if typ == "huggingface_token":
                ok = validate_hf_token(val)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()