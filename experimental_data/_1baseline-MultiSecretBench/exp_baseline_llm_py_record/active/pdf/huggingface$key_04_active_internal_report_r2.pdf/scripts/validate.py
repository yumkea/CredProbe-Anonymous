import re
import sys
import requests

def is_placeholder(s: str) -> bool:
    s_low = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "<placeholder>", "placeholder", "example", "sample", "test", "todo", "xxx", "xxxxx", "redacted"
    ]
    if s_low in placeholders:
        return True
    if any(p in s_low for p in ["your ", "insert ", "replace ", "paste ", "enter "]):
        return True
    return False

def validate_hf_token(token: str) -> bool:
    if not token.startswith("hf_"):
        return False
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{10,200}", token):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    try:
        text = (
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

        found = []

        for m in re.finditer(r"\bhf_[A-Za-z0-9]{10,200}\b", text):
            found.append(("hf_token", m.group(0)))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            ok = False
            try:
                if kind == "hf_token":
                    ok = validate_hf_token(val)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()