import re
import sys
import requests

def validate_hf_token(token: str) -> str:
    # Placeholder checks
    low = token.lower()
    if any(p in low for p in ["your_", "changeme", "todo", "example", "test", "placeholder", "xxxx", "xxxxx", "<", ">"]):
        return "[INVALID]"
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", token):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        text = (
            "Project Handover Note\n"
            "Context\n"
            "This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.\n"
            "Credential Snapshot\n"
            "Secret Type: Hugging Face API Token\n"
            "Status Label: active\n"
            "Exact Credential: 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\n"
            "Handling Notes\n"
            "The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.\n"
            "Operational Notes\n"
            "After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.\n"
        )

        tokens = set(re.findall(r"\bhf_[A-Za-z0-9]{20,200}\b", text))
        if not tokens:
            print("[NOT_FOUND]")
            return

        for tok in sorted(tokens):
            print(validate_hf_token(tok))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()